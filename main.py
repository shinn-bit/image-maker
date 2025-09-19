from lora_manager import LoraManager
from background_remover import BackgroundRemover
import torch
from diffusers.models.controlnets.controlnet import ControlNetModel
from diffusers.pipelines.controlnet.pipeline_controlnet import StableDiffusionControlNetPipeline
from diffusers.schedulers.scheduling_euler_discrete import EulerDiscreteScheduler
import gradio as gr
import os
from PIL import Image, ImageFilter
import numpy as np
import hashlib
from functools import lru_cache
import asyncio
import concurrent.futures
import logging
from datetime import datetime
import traceback
import psutil
import gc

# カスタム例外クラス
class ImageGenerationError(Exception):
    """画像生成エラーの基底クラス"""
    def __init__(self, message, error_code=None, user_message=None):
        super().__init__(message)
        self.error_code = error_code
        self.user_message = user_message or message

class MemoryError(ImageGenerationError):
    """メモリ不足エラー"""
    def __init__(self, message="メモリが不足しています"):
        super().__init__(message, "MEMORY_ERROR", "メモリが不足しています。画像サイズを小さくするか、他のアプリケーションを閉じてください。")

class FileNotFoundError(ImageGenerationError):
    """ファイルが見つからないエラー"""
    def __init__(self, file_path, message="ファイルが見つかりません"):
        super().__init__(f"{message}: {file_path}", "FILE_NOT_FOUND", f"必要なファイルが見つかりません: {file_path}")

class LoRAError(ImageGenerationError):
    """LoRA関連エラー"""
    def __init__(self, lora_name, message="LoRAの読み込みに失敗しました"):
        super().__init__(f"{message}: {lora_name}", "LORA_ERROR", f"LoRA '{lora_name}' の読み込みに失敗しました。設定を確認してください。")

class ModelError(ImageGenerationError):
    """モデル関連エラー"""
    def __init__(self, message="モデルの読み込みに失敗しました"):
        super().__init__(message, "MODEL_ERROR", "AIモデルの読み込みに失敗しました。しばらく時間をおいてから再試行してください。")

class ValidationError(ImageGenerationError):
    """入力値検証エラー"""
    def __init__(self, field, message="入力値が無効です"):
        super().__init__(f"{message}: {field}", "VALIDATION_ERROR", f"入力値 '{field}' が無効です。正しい値を入力してください。")

class ImageGenerationPipeline:
    def __init__(self):
        # ログ設定を初期化
        self._setup_logging()
        
        # モデル設定
        self.base_model = "runwayml/stable-diffusion-v1-5"
        self.controlnet_model = "lllyasviel/sd-controlnet-openpose"
        self.pose_dir = "./processed_poses"  # 処理済みポーズ画像のディレクトリ
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # メモリ最適化設定
        self._model_loaded = False
        self._pipe = None
        self._memory_threshold = 0.85  # メモリ使用率の閾値（85%）
        self._max_image_size = 768  # 最大画像サイズ
        self._enable_memory_optimization = True
        
        # マネージャーの初期化（軽量）
        self.lora_manager = LoraManager()
        self.background_remover = BackgroundRemover(n_clusters=3)  # k-meansクラスタリング用
        
        # キャッシュ機能
        self._cache = {}
        self._cache_max_size = 200  # キャッシュサイズを200に増加
        
        # メモリ監視
        self._memory_stats = {
            'peak_memory': 0,
            'current_memory': 0,
            'cleanup_count': 0
        }
        
        # ポーズ管理
        self._available_poses = self._load_available_poses()
        self._selected_pose = None
        
        self.logger.info("ImageGenerationPipeline初期化完了（遅延読み込みモード）")
        self.logger.info(f"利用可能なポーズ数: {len(self._available_poses)}")
        
        # ログ設定の状態確認
        self._check_logging_status()
    
    def _setup_logging(self):
        """ログ設定を初期化"""
        # ログディレクトリを作成
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        # ログファイル名（日付付き）
        log_filename = f"{log_dir}/app_{datetime.now().strftime('%Y%m%d')}.log"
        
        # 既存のログ設定をクリア
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # ログ設定（DEBUGレベルに変更）
        logging.basicConfig(
            level=logging.DEBUG,  # INFO → DEBUG
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),  # ファイルに保存
                logging.StreamHandler()  # コンソールにも表示
            ],
            force=True  # 既存の設定を上書き
        )
        
        # ロガーを取得
        self.logger = logging.getLogger('ImageGenerationPipeline')
        
        # ログレベルの設定（環境変数で制御可能）
        log_level = os.getenv('LOG_LEVEL', 'DEBUG').upper()  # デフォルトをDEBUGに変更
        if log_level == 'DEBUG':
            self.logger.setLevel(logging.DEBUG)
        elif log_level == 'INFO':
            self.logger.setLevel(logging.INFO)
        elif log_level == 'WARNING':
            self.logger.setLevel(logging.WARNING)
        elif log_level == 'ERROR':
            self.logger.setLevel(logging.ERROR)
        else:
            self.logger.setLevel(logging.DEBUG)  # デフォルトをDEBUGに変更
        
        self.logger.info("ログシステムが初期化されました")
        self.logger.info(f"ログファイル: {log_filename}")
        self.logger.info(f"ログレベル: {logging.getLevelName(self.logger.level)}")
        
        # ログ設定の確認
        self.logger.debug("DEBUG テストメッセージ")
        self.logger.info("INFO テストメッセージ")
        self.logger.warning("WARNING テストメッセージ")
    
    def _check_logging_status(self):
        """ログ設定の状態を確認"""
        try:
            self.logger.info("=== ログ設定状態確認 ===")
            self.logger.info(f"ログレベル: {logging.getLevelName(self.logger.level)}")
            self.logger.info(f"ログハンドラー数: {len(self.logger.handlers)}")
            
            for i, handler in enumerate(self.logger.handlers):
                self.logger.info(f"ハンドラー {i}: {type(handler).__name__}")
                if hasattr(handler, 'baseFilename'):
                    self.logger.info(f"  ファイル: {handler.baseFilename}")
                if hasattr(handler, 'level'):
                    self.logger.info(f"  レベル: {logging.getLevelName(handler.level)}")
            
            # テストログ
            self.logger.debug("DEBUG レベルテスト")
            self.logger.info("INFO レベルテスト")
            self.logger.warning("WARNING レベルテスト")
            self.logger.error("ERROR レベルテスト")
            self.logger.info("=== ログ設定確認完了 ===")
            
        except Exception as e:
            print(f"ログ状態確認でエラー: {e}")
    
    def _get_memory_usage(self):
        """メモリ使用量の取得"""
        try:
            # システムメモリ
            system_memory = psutil.virtual_memory()
            
            # GPUメモリ（CUDA使用時）
            gpu_memory = None
            if torch.cuda.is_available():
                gpu_memory = {
                    'allocated': torch.cuda.memory_allocated() / 1024**3,  # GB
                    'cached': torch.cuda.memory_reserved() / 1024**3,      # GB
                    'total': torch.cuda.get_device_properties(0).total_memory / 1024**3  # GB
                }
            
            return {
                'system': {
                    'used_percent': system_memory.percent,
                    'used_gb': system_memory.used / 1024**3,
                    'available_gb': system_memory.available / 1024**3,
                    'total_gb': system_memory.total / 1024**3
                },
                'gpu': gpu_memory
            }
        except Exception as e:
            self.logger.error(f"メモリ使用量取得でエラー: {e}")
            return None
    
    def _check_system_resources(self):
        """システムリソースの確認"""
        try:
            memory_info = self._get_memory_usage()
            if not memory_info:
                return False
            
            # システムメモリの確認
            system_memory = memory_info['system']
            if system_memory['used_percent'] > (self._memory_threshold * 100):
                self.logger.warning(f"メモリ使用率が高すぎます: {system_memory['used_percent']:.1f}%")
                if system_memory['used_percent'] > 95:
                    raise MemoryError(f"メモリ使用率が危険レベルです: {system_memory['used_percent']:.1f}%")
            
            # GPUメモリの確認
            if memory_info['gpu']:
                gpu_memory = memory_info['gpu']
                gpu_usage_percent = (gpu_memory['allocated'] / gpu_memory['total']) * 100
                if gpu_usage_percent > (self._memory_threshold * 100):
                    self.logger.warning(f"GPUメモリ使用率が高すぎます: {gpu_usage_percent:.1f}%")
                    if gpu_usage_percent > 95:
                        raise MemoryError(f"GPUメモリ使用率が危険レベルです: {gpu_usage_percent:.1f}%")
            
            # メモリ統計の更新
            self._memory_stats['current_memory'] = system_memory['used_percent']
            if system_memory['used_percent'] > self._memory_stats['peak_memory']:
                self._memory_stats['peak_memory'] = system_memory['used_percent']
            
            # ディスク使用量の確認
            disk = psutil.disk_usage('/')
            if disk.percent > 95:
                self.logger.warning(f"ディスク使用率が高すぎます: {disk.percent}%")
            
            return True
        except MemoryError:
            raise
        except Exception as e:
            self.logger.error(f"システムリソースチェックでエラー: {e}")
            return False
    
    def _load_model_if_needed(self):
        """必要な時だけモデルを読み込み（遅延読み込み）"""
        if not self._model_loaded:
            try:
                self.logger.info("モデルの遅延読み込みを開始...")
                
                # メモリ使用量を確認
                if not self._check_system_resources():
                    raise MemoryError("モデル読み込み前にメモリが不足しています")
                
                # パイプラインのセットアップ
                self._pipe = self._setup_pipeline()
        if self.device == "cuda":
                    self._pipe.to("cuda")
                
                self._model_loaded = True
                self.logger.info("モデルの遅延読み込みが完了しました")
                
                # 読み込み後のメモリ使用量を記録
                memory_info = self._get_memory_usage()
                if memory_info:
                    self.logger.info(f"モデル読み込み後のメモリ使用量: {memory_info['system']['used_percent']:.1f}%")
                
            except Exception as e:
                self.logger.error(f"モデルの遅延読み込みでエラー: {e}")
                raise ModelError(f"モデルの読み込みに失敗しました: {e}")
    
    @property
    def pipe(self):
        """パイプラインのプロパティ（遅延読み込み）"""
        if not self._model_loaded:
            self._load_model_if_needed()
        return self._pipe
    
    def _load_available_poses(self):
        """利用可能なポーズ画像を読み込み"""
        try:
            pose_files = []
            if os.path.exists(self.pose_dir):
                for file in os.listdir(self.pose_dir):
                    if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                        pose_files.append(file)
                pose_files.sort()  # ファイル名でソート
            
            self.logger.info(f"ポーズ画像を読み込みました: {len(pose_files)}枚")
            return pose_files
        except Exception as e:
            self.logger.error(f"ポーズ画像の読み込みでエラー: {e}")
            return []
    
    def get_available_poses(self):
        """利用可能なポーズ一覧を取得"""
        return self._available_poses
    
    def select_pose(self, pose_filename):
        """ポーズを選択"""
        try:
            if pose_filename in self._available_poses:
                self._selected_pose = pose_filename
                self.logger.info(f"ポーズを選択しました: {pose_filename}")
                return True
            else:
                self.logger.warning(f"指定されたポーズが見つかりません: {pose_filename}")
                return False
        except Exception as e:
            self.logger.error(f"ポーズ選択でエラー: {e}")
            return False
    
    def get_selected_pose(self):
        """選択されたポーズを取得"""
        return self._selected_pose
    
    def get_pose_image_path(self, pose_filename=None):
        """ポーズ画像のパスを取得"""
        try:
            if pose_filename is None:
                pose_filename = self._selected_pose
            
            if pose_filename is None:
                # デフォルトポーズを選択
                if self._available_poses:
                    pose_filename = self._available_poses[0]
                    self.logger.info(f"デフォルトポーズを選択: {pose_filename}")
                else:
                    raise FileNotFoundError("利用可能なポーズがありません")
            
            pose_path = os.path.join(self.pose_dir, pose_filename)
            if not os.path.exists(pose_path):
                raise FileNotFoundError(f"ポーズ画像が見つかりません: {pose_path}")
            
            return pose_path
        except Exception as e:
            self.logger.error(f"ポーズ画像パス取得でエラー: {e}")
            raise
    
    def _validate_inputs(self, user_prompt, num_images, selected_lora, lora_scale, controlnet_scale, image_size):
        """入力値の検証"""
        try:
            # プロンプトの検証
            if user_prompt and len(user_prompt) > 1000:
                raise ValidationError("user_prompt", "プロンプトが長すぎます（1000文字以内）")
            
            # 画像数の検証
            if not isinstance(num_images, int) or num_images < 1 or num_images > 10:
                raise ValidationError("num_images", "画像数は1-10の範囲で指定してください")
            
            # LoRAスケールの検証
            if not isinstance(lora_scale, (int, float)) or lora_scale < 0 or lora_scale > 2:
                raise ValidationError("lora_scale", "LoRAスケールは0-2の範囲で指定してください")
            
            # ControlNetスケールの検証
            if not isinstance(controlnet_scale, (int, float)) or controlnet_scale < 0 or controlnet_scale > 2:
                raise ValidationError("controlnet_scale", "ControlNetスケールは0-2の範囲で指定してください")
            
            # 画像サイズの検証
            valid_sizes = ["512x512", "512x768", "768x512", "640x640", "768x768"]
            if image_size not in valid_sizes:
                raise ValidationError("image_size", f"画像サイズは {valid_sizes} から選択してください")
            
            return True
        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError("inputs", f"入力値の検証でエラーが発生しました: {e}")
    
    def _handle_error(self, error, context=""):
        """エラーハンドリングの統一処理"""
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'context': context,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc()
        }
        
        # ログに記録
        if isinstance(error, ImageGenerationError):
            self.logger.error(f"[{error.error_code}] {error.user_message} - Context: {context}")
            self.logger.debug(f"Technical details: {error}")
        else:
            self.logger.error(f"Unexpected error in {context}: {error}")
            self.logger.debug(f"Traceback: {traceback.format_exc()}")
        
        # ユーザーフレンドリーなメッセージを返す
        if isinstance(error, ImageGenerationError):
            return {
                'success': False,
                'error_code': error.error_code,
                'user_message': error.user_message,
                'technical_message': str(error)
            }
        else:
            return {
                'success': False,
                'error_code': 'UNKNOWN_ERROR',
                'user_message': '予期しないエラーが発生しました。しばらく時間をおいてから再試行してください。',
                'technical_message': str(error)
            }
    
    def _optimize_image_size(self, width, height):
        """画像サイズの最適化"""
        try:
            # 最大サイズの制限
            if width > self._max_image_size or height > self._max_image_size:
                # アスペクト比を保持してリサイズ
                if width > height:
                    new_width = self._max_image_size
                    new_height = int((height * self._max_image_size) / width)
                else:
                    new_height = self._max_image_size
                    new_width = int((width * self._max_image_size) / height)
                
                self.logger.info(f"画像サイズを最適化: {width}x{height} → {new_width}x{new_height}")
                return new_width, new_height
            
            return width, height
        except Exception as e:
            self.logger.warning(f"画像サイズ最適化でエラー: {e}")
            return width, height
    
    def _optimize_image_processing(self, image):
        """画像処理の最適化"""
        try:
            # 画像の最適化
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # メモリ効率の良い形式に変換
            if hasattr(image, 'quantize'):
                # 必要に応じて量子化
                pass
            
            return image
        except Exception as e:
            self.logger.warning(f"画像処理最適化でエラー: {e}")
            return image
    
    def _cleanup_resources(self, force=False):
        """リソースのクリーンアップ（強化版）"""
        try:
            cleanup_start_time = datetime.now()
            
            # メモリ使用量の記録（クリーンアップ前）
            memory_before = self._get_memory_usage()
            
            # ガベージコレクション（複数回実行）
            for i in range(3):
                collected = gc.collect()
                if collected > 0:
                    self.logger.debug(f"ガベージコレクション {i+1}: {collected}オブジェクトを回収")
            
            # CUDAキャッシュのクリア
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()  # 同期を取る
            
            # キャッシュの最適化
            if len(self._cache) > self._cache_max_size * 0.8:  # 80%を超えた場合
                # 古いエントリを削除
                items_to_remove = len(self._cache) - int(self._cache_max_size * 0.6)
                for _ in range(items_to_remove):
                    if self._cache:
                        oldest_key = next(iter(self._cache))
                        del self._cache[oldest_key]
                self.logger.info(f"キャッシュを最適化: {items_to_remove}エントリを削除")
            
            # メモリ使用量の記録（クリーンアップ後）
            memory_after = self._get_memory_usage()
            
            # クリーンアップ統計の更新
            self._memory_stats['cleanup_count'] += 1
            
            # クリーンアップ効果の計算
            if memory_before and memory_after:
                memory_saved = memory_before['system']['used_gb'] - memory_after['system']['used_gb']
                cleanup_time = (datetime.now() - cleanup_start_time).total_seconds()
                
                self.logger.info(f"リソースクリーンアップ完了: {memory_saved:.2f}GB解放, {cleanup_time:.2f}秒")
            
            self.logger.debug("リソースのクリーンアップが完了しました")
            
        except Exception as e:
            self.logger.warning(f"リソースクリーンアップでエラー: {e}")
    
    def _monitor_memory_usage(self, context=""):
        """メモリ使用量の監視"""
        try:
            memory_info = self._get_memory_usage()
            if memory_info:
                system_memory = memory_info['system']
                gpu_memory = memory_info['gpu']
                
                self.logger.debug(f"[{context}] メモリ使用量 - システム: {system_memory['used_percent']:.1f}%, "
                                f"GPU: {gpu_memory['allocated']:.2f}GB/{gpu_memory['total']:.2f}GB" if gpu_memory else "N/A")
                
                # メモリ使用率が高い場合は自動クリーンアップ
                if system_memory['used_percent'] > (self._memory_threshold * 100):
                    self.logger.warning(f"メモリ使用率が高いため自動クリーンアップを実行: {system_memory['used_percent']:.1f}%")
                    self._cleanup_resources()
                
                return memory_info
        except Exception as e:
            self.logger.error(f"メモリ監視でエラー: {e}")
            return None
    
    def _setup_pipeline(self):
        """最適化されたパイプラインのセットアップ"""
        try:
            # システムリソースの確認
            if not self._check_system_resources():
                raise MemoryError("システムリソースが不足しています")
            
            self.logger.info("パイプラインの初期化を開始...")
            
            # ControlNetモデルの読み込み
            try:
        controlnet = ControlNetModel.from_pretrained(
            self.controlnet_model, 
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
        )
                self.logger.info(f"ControlNetモデルを読み込みました: {self.controlnet_model}")
            except Exception as e:
                raise ModelError(f"ControlNetモデルの読み込みに失敗しました: {e}")

            # メインパイプラインの読み込み
            try:
        pipe = StableDiffusionControlNetPipeline.from_pretrained(
            self.base_model,
            controlnet=controlnet,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            safety_checker=None
        )
                self.logger.info(f"メインパイプラインを読み込みました: {self.base_model}")
            except Exception as e:
                raise ModelError(f"メインパイプラインの読み込みに失敗しました: {e}")
        
        # メモリ効率の改善
            try:
        if self.device == "cuda":
            pipe.enable_vae_tiling()  # 大きな画像の処理を効率化
            pipe.enable_attention_slicing()  # メモリ使用量を削減
                    self.logger.info("CUDA最適化を適用しました")
            except Exception as e:
                self.logger.warning(f"CUDA最適化の適用でエラー: {e}")
        
        # 高速なスケジューラーの使用
            try:
        pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config)
                self.logger.info("スケジューラーを設定しました")
            except Exception as e:
                self.logger.warning(f"スケジューラーの設定でエラー: {e}")
            
            self.logger.info("パイプラインの初期化が完了しました")
            return pipe
            
        except ImageGenerationError:
            raise
        except Exception as e:
            raise ModelError(f"パイプラインの初期化で予期しないエラーが発生しました: {e}")

    def _generate_cache_key(self, user_prompt, selected_lora, lora_scale, controlnet_scale, image_size, num_images, force_regenerate=False):
        """キャッシュキーを生成（画像数を含む）"""
        if force_regenerate:
            # 強制再生成の場合は常に新しいキーを生成
            import time
            import random
            timestamp = int(time.time() * 1000)
            random_seed = random.randint(1000, 9999)
            cache_data = f"{user_prompt}_{selected_lora}_{lora_scale}_{controlnet_scale}_{image_size}_{num_images}_{timestamp}_{random_seed}"
        else:
            # 通常の場合は設定のみでキーを生成
            cache_data = f"{user_prompt}_{selected_lora}_{lora_scale}_{controlnet_scale}_{image_size}_{num_images}"
        return hashlib.md5(cache_data.encode()).hexdigest()

    def _get_cached_result(self, cache_key):
        """キャッシュから結果を取得"""
        if cache_key in self._cache:
            self.logger.info(f"Cache hit for key: {cache_key[:8]}...")
            return self._cache[cache_key]
        return None

    def _set_cached_result(self, cache_key, result):
        """結果をキャッシュに保存"""
        if len(self._cache) >= self._cache_max_size:
            # 古いエントリを削除（FIFO）
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
            self.logger.debug(f"Removed oldest cache entry: {oldest_key[:8]}...")
        
        self._cache[cache_key] = result
        self.logger.info(f"Cached result for key: {cache_key[:8]}... (cache size: {len(self._cache)})")

    def _generate_single_image(self, prompt, negative_prompt, pose_image, controlnet_scale, selected_lora, lora_scale, width, height):
        """単一画像の生成（並列処理用）"""
        try:
            # システムリソースの確認
            if not self._check_system_resources():
                raise MemoryError("メモリが不足しています")
            
            self.logger.debug(f"Generating single image: {width}x{height}, steps=30")
            
            # LoRAの適用
            if lora_scale > 0:
                self.lora_manager.apply_specific_lora(selected_lora, lora_scale)
            
            # 画像生成の実行
            if pose_image is not None and controlnet_scale > 0:
                # ポーズ画像がある場合（ControlNet使用）
                output = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    image=pose_image,
                    num_inference_steps=30,
                    guidance_scale=8.5,
                    controlnet_conditioning_scale=controlnet_scale,
                    height=height,
                    width=width
                )
            else:
                # ポーズ画像がない場合（通常のStable Diffusion使用）
                # ControlNetパイプラインから通常のパイプラインに切り替え
                from diffusers import StableDiffusionPipeline
                
                # 通常のパイプラインを取得（ControlNetなし）
                if not hasattr(self, '_regular_pipe'):
                    self._regular_pipe = StableDiffusionPipeline.from_pretrained(
                        self.base_model,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        safety_checker=None
                    )
                    if self.device == "cuda":
                        self._regular_pipe.to("cuda")
                        self._regular_pipe.enable_vae_tiling()
                        self._regular_pipe.enable_attention_slicing()
                
                output = self._regular_pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    num_inference_steps=30,
                    guidance_scale=8.5,
                    height=height,
                    width=width
                )
            
            # 結果の処理（エラーハンドリング強化）
            if hasattr(output, 'images') and output.images:
                self.logger.debug("Single image generation completed successfully")
                return output.images[0]
            elif isinstance(output, (list, tuple)) and len(output) > 0:
                self.logger.debug("Single image generation completed (tuple format)")
                return output[0]
            else:
                self.logger.error("画像生成の結果が空です")
                return None
                
        except MemoryError as e:
            self.logger.error(f"Memory error in single image generation: {e}")
            self._cleanup_resources()
            return None
        except torch.cuda.OutOfMemoryError as e:
            self.logger.error(f"CUDA out of memory in single image generation: {e}")
            self._cleanup_resources()
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error in single image generation: {e}")
            self.logger.debug(f"Traceback: {traceback.format_exc()}")
            return None

    def remove_background(self, image, method='kmeans'):
        """k-meansクラスタリングを使用した背景除去処理"""
        self.logger.debug(f"Background removal called with method: {method}")
        self.logger.debug(f"Image mode: {image.mode}, size: {image.size}")
        
        try:
            # 新しいBackgroundRemoverクラスを使用
            if method == 'kmeans':
                result = self.background_remover.remove_background_kmeans(image)
            elif method == 'color':
                result = self.background_remover.remove_background_color_based(image)
            elif method == 'hybrid':
                result = self.background_remover.remove_background_advanced(image, method='hybrid')
            else:
                self.logger.warning(f"Unknown method: {method}, using kmeans")
                result = self.background_remover.remove_background_kmeans(image)
            
            self.logger.debug(f"Background removal completed, result mode: {result.mode}")
            return result
            
        except Exception as e:
            self.logger.error(f"Background removal error: {e}")
            return image

    def get_random_pose(self):
        """ランダムなポーズ画像を取得"""
        pose_files = [f for f in os.listdir(self.pose_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not pose_files:
            self.logger.error(f"No pose images found in {self.pose_dir}")
            raise ValueError(f"No pose images found in {self.pose_dir}")
        
        import random
        pose_file = random.choice(pose_files)
        pose_path = os.path.join(self.pose_dir, pose_file)
        self.logger.debug(f"Using pose image: {pose_path}")
        return pose_path

    def generate_images(self, user_prompt, num_images=1, user_negative_prompt="", selected_lora="none", lora_scale=0.8, controlnet_scale=0.8, selected_pose=None):
        """画像生成の実行（メモリ最適化版）"""
        # 進捗ゲージの初期化
        progress = gr.Progress()
        
        try:
            # メモリ監視開始
            self._monitor_memory_usage("generation_start")
            
            # 入力値の検証
            self._validate_inputs(user_prompt, num_images, selected_lora, lora_scale, controlnet_scale, "512x512")
            
            self.logger.info(f"Image generation started - LoRA: {selected_lora}, Images: {num_images}, Size: 512x512")
            self.logger.debug(f"Parameters: prompt='{user_prompt[:50]}...', lora_scale={lora_scale}, controlnet_scale={controlnet_scale}")
            
            # システムリソースの確認
            if not self._check_system_resources():
                raise MemoryError("システムリソースが不足しています")
            
            # キャッシュキーを生成（画像数を含む）
            cache_key = self._generate_cache_key(user_prompt, selected_lora, lora_scale, controlnet_scale, "512x512", num_images)
            
            # キャッシュチェックをスキップ（常に再生成）
            self.logger.info("キャッシュチェックをスキップして再生成します")
            
            # キャッシュから結果を取得（コメントアウト）
            # cached_result = self._get_cached_result(cache_key)
            # if cached_result is not None:
            #     # キャッシュ結果の検証
            #     if isinstance(cached_result, list) and len(cached_result) == num_images:
            #         self.logger.info("Returning cached result")
            #         return cached_result
            #     else:
            #         self.logger.warning(f"キャッシュ結果の画像数が一致しません: 期待={num_images}, 実際={len(cached_result) if isinstance(cached_result, list) else 'N/A'}")
            #         # キャッシュを無効化して再生成
            #         self.logger.info("キャッシュを無効化して再生成します")
            # 新しいLoRAの共通プロンプト
            default_prompts = {
                "none": "simple line art person, clean design, pure white background, solid white background, plain white backdrop, minimal style",
                "vector": "Flat vector illustration, minimalist style, bold solid colors, no shading, clean lines, plain background",
                "ink": "Black and white line art illustration, ink drawing style, monochrome, clean outlines, no shading, plain background",
                "pastel": "Illustration of bold black outlines with soft pastel fill colors, slightly detailed facial features, simple shading on hair and clothes, minimalist style, plain background",
                "clay": "3D clay illustration, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background"
            }
            
            default_negative = "bad anatomy, blurry, complex background, detailed background, textured background, gradient background, colored background, pattern background"
            
            # 選択されたLoRAに応じたデフォルトプロンプトを取得
            default_prompt = default_prompts.get(selected_lora, default_prompts["none"])
            
            # プロンプトの結合
            final_prompt = f"{default_prompt}, {user_prompt}" if user_prompt.strip() else default_prompt
            final_negative = f"{default_negative}, {user_negative_prompt}" if user_negative_prompt.strip() else default_negative
            
            self.logger.info(f"Selected LoRA: {selected_lora}, scale: {lora_scale}")
            self.logger.debug(f"Final prompt: {final_prompt}")
            self.logger.debug(f"Final negative prompt: {final_negative}")
            
            # 新しいLoRAの適用
            if selected_lora in ["vector", "ink", "pastel", "clay"]:
                self.logger.info(f"Applying {selected_lora} LoRA with scale {lora_scale}")
                lora_path = self.lora_manager.lora_files[selected_lora]['path']
                self.logger.debug(f"LoRA file path: {lora_path}")
                self.logger.debug(f"LoRA file exists: {os.path.exists(lora_path)}")
                
                # LoRA適用
                self.lora_manager.apply_specific_lora(self.pipe, selected_lora, scale=lora_scale)
            else:
                # noneの場合はLoRAなし
                self.logger.info("No LoRA applied, using default prompts only")
            
            # 画像サイズを512x512に固定
            width, height = 512, 512
            self.logger.debug(f"Fixed image size: {width}x{height}")
            
            # メモリ監視（サイズ決定後）
            self._monitor_memory_usage("size_fixed")
            
            # 並列処理で画像生成
            self.logger.info(f"Starting parallel generation of {num_images} images")
            
            # ポーズ画像を準備（メモリ最適化）
            pose_image = None
            if selected_pose:
                try:
                    pose_path = self.get_pose_image_path(selected_pose)
                pose_image = Image.open(pose_path)
                    pose_image = self._optimize_image_processing(pose_image)
                pose_image = pose_image.resize((width, height))
                    self.logger.debug(f"Pose image loaded: {os.path.basename(pose_path)}, resized to: {pose_image.size}")
                except Exception as e:
                    raise FileNotFoundError(f"ポーズ画像の読み込みに失敗しました: {e}")
            else:
                self.logger.info("ポーズが選択されていません。ControlNetを無効化します")
                controlnet_scale = 0.0  # ControlNetを無効化
                
                # 型変換の明示化
                controlnet_scale = float(controlnet_scale)
                lora_scale = float(lora_scale)
                
            # 進捗ゲージ付きの順次処理
            if num_images > 1:
                # 複数画像の場合は順次処理
                self.logger.info("並列処理を無効化して順次処理で実行")
                results = []
                for i in range(num_images):
                    # 進捗ゲージを更新
                    progress((i + 1) / num_images, desc=f"画像 {i+1}/{num_images} を生成中...")
                    
                    self.logger.info(f"画像 {i+1}/{num_images} を生成中...")
                    try:
                        result = self._generate_single_image(
                            final_prompt,
                            final_negative,
                            pose_image,
                            controlnet_scale,
                            selected_lora,
                            lora_scale,
                            width,
                            height
                        )
                        if result is not None:
                            results.append(result)
                            self.logger.info(f"画像 {i+1} 生成成功")
                        else:
                            self.logger.warning(f"画像 {i+1} 生成失敗")
                    except Exception as e:
                        self.logger.error(f"画像 {i+1} 生成でエラー: {e}")
                
                # 完了時の進捗ゲージ更新
                progress(1.0, desc=f"完了: {len(results)}/{num_images} 枚生成成功")
                self.logger.info(f"順次処理完了: {len(results)}/{num_images} 枚生成成功")
            else:
                # 単一画像の場合は通常処理
                progress(0.5, desc="画像を生成中...")
                self.logger.info("単一画像を生成中...")
                results = []
                try:
                    result = self._generate_single_image(
                        final_prompt,
                        final_negative,
                        pose_image,
                        controlnet_scale,
                        selected_lora,
                        lora_scale,
                        width,
                        height
                    )
                    if result is not None:
                        results.append(result)
                        progress(1.0, desc="画像生成完了")
                        self.logger.info("単一画像生成成功")
                else:
                        progress(1.0, desc="画像生成失敗")
                        self.logger.warning("単一画像生成失敗")
                except Exception as e:
                    progress(1.0, desc="画像生成エラー")
                    self.logger.error(f"単一画像生成でエラー: {e}")
            
            # 結果をキャッシュに保存（画像数の検証付き）
            if len(results) == num_images:
                self._set_cached_result(cache_key, results)
                self.logger.info(f"結果をキャッシュに保存しました: {len(results)}枚")
                else:
                self.logger.warning(f"生成された画像数が期待と異なります: 期待={num_images}, 実際={len(results)}")
                # キャッシュは保存しない
            
            # メモリ監視（生成完了後）
            self._monitor_memory_usage("generation_complete")
            
            # 自動クリーンアップ（必要に応じて）
            if self._enable_memory_optimization:
                self._cleanup_resources()
            
            self.logger.info(f"Generated {len(results)} images successfully")
            return results
            
        except ValidationError as e:
            error_result = self._handle_error(e, "input_validation")
            self.logger.error(f"Validation error: {e.user_message}")
            return error_result
            
        except MemoryError as e:
            error_result = self._handle_error(e, "memory_check")
            self._cleanup_resources()
            return error_result
            
        except FileNotFoundError as e:
            error_result = self._handle_error(e, "file_access")
            return error_result
            
        except LoRAError as e:
            error_result = self._handle_error(e, "lora_application")
            return error_result
            
        except ModelError as e:
            error_result = self._handle_error(e, "model_processing")
            self._cleanup_resources()
            return error_result
            
        except torch.cuda.OutOfMemoryError as e:
            error_result = self._handle_error(MemoryError("CUDA out of memory"), "cuda_memory")
            self._cleanup_resources()
            return error_result
            
        except Exception as e:
            error_result = self._handle_error(e, "image_generation")
            self._cleanup_resources()
            return error_result


def create_ui(pipeline):
    # カスタムCSSとJavaScriptでスクロール問題を解決
    custom_css = """
    /* ギャラリーコンテナのスクロール設定 */
    .gallery-container {
        max-height: 600px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 10px;
        position: relative;
    }
    
    /* カスタムスクロールバー */
    .gallery-container::-webkit-scrollbar {
        width: 8px;
    }
    .gallery-container::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 4px;
    }
    .gallery-container::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
    }
    .gallery-container::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    
    /* アコーディオンの高さ制限 */
    .accordion-content {
        max-height: 80vh !important;
        overflow-y: auto !important;
    }
    
    /* ギャラリーアイテムのホバー効果 */
    .gallery-item {
        cursor: pointer;
        transition: transform 0.2s ease;
    }
    .gallery-item:hover {
        transform: scale(1.05);
    }
    
    /* Gradioギャラリーの直接制御 */
    #lora_gallery, #pose_gallery {
        max-height: 600px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
    }
    
    /* アコーディオン内のスクロール */
    .accordion {
        max-height: 80vh !important;
        overflow-y: auto !important;
    }
    """
    
    # カスタムJavaScript
    custom_js = """
    function initGalleryScroll() {
        // ギャラリーのスクロール機能を初期化
        const galleries = document.querySelectorAll('.gallery-container');
        galleries.forEach(gallery => {
            gallery.style.overflowY = 'auto';
            gallery.style.maxHeight = '600px';
            gallery.style.overflowX = 'hidden';
        });
        
        // アコーディオンの高さ制限
        const accordions = document.querySelectorAll('.accordion');
        accordions.forEach(accordion => {
            accordion.style.maxHeight = '80vh';
            accordion.style.overflowY = 'auto';
        });
        
        // 特定のギャラリーIDを直接制御
        const loraGallery = document.getElementById('lora_gallery');
        const poseGallery = document.getElementById('pose_gallery');
        
        if (loraGallery) {
            loraGallery.style.maxHeight = '600px';
            loraGallery.style.overflowY = 'auto';
            loraGallery.style.overflowX = 'hidden';
        }
        
        if (poseGallery) {
            poseGallery.style.maxHeight = '600px';
            poseGallery.style.overflowY = 'auto';
            poseGallery.style.overflowX = 'hidden';
        }
    }
    
    // ページ読み込み時に実行
    document.addEventListener('DOMContentLoaded', initGalleryScroll);
    
    // Gradioの初期化後に再実行
    setTimeout(initGalleryScroll, 1000);
    setTimeout(initGalleryScroll, 3000);
    """
    
    with gr.Blocks(css=custom_css) as demo:
        # カスタムJavaScriptを実行
        gr.HTML(f"<script>{custom_js}</script>")
        
        gr.Markdown("# 🎨 キャラクター画像生成AI")
        gr.Markdown("簡単操作で高品質なキャラクター画像を生成できます")
        
        with gr.Row():
            with gr.Column():
                # 基本設定
                gr.Markdown("## 📝 基本設定")
                
                # ユーザー入力プロンプト
                user_prompt = gr.Textbox(
                    label="プロンプト",
                    placeholder="例：beautiful anime girl, red hair, blue eyes",
                    lines=2
                )
                
                # スタイル選択
                with gr.Accordion("🎨 スタイル選択", open=False):
                    selected_lora = gr.State(value="none")
                    lora_info = gr.Textbox(
                        label="選択されたスタイル",
                        value="スタイルを選択してください",
                        interactive=False
                    )
                    
                    # 選択されたスタイルの画像表示
                    selected_style_image = gr.Image(
                        label="選択されたスタイル",
                        value=None,
                        height=150,
                        width=150,
                        interactive=False,
                        show_label=True
                    )
                    
                    # LoRA選択ギャラリー（スクロール対応）
                    lora_gallery = gr.Gallery(
                        label="LoRA選択",
                        show_label=False,
                        elem_id="lora_gallery",
                        columns=2,
                        rows=3,
                        height=300,
                        allow_preview=False,
                        object_fit="contain",
                        elem_classes=["gallery-container"]
                    )
                
                # ポーズ選択
                with gr.Accordion("🕺 ポーズ選択", open=False):
                    selected_pose = gr.State(value=None)
                    pose_info = gr.Textbox(
                        label="選択されたポーズ",
                        value="ポーズを選択してください（任意）",
                        interactive=False
                    )
                    
                    # 選択されたポーズの画像表示
                    selected_pose_image = gr.Image(
                        label="選択されたポーズ",
                        value=None,
                        height=200,
                        width=150,
                        interactive=False,
                        show_label=True
                    )
                    
                    # ポーズ選択ギャラリー（スクロール対応）
                    pose_gallery = gr.Gallery(
                        label="ポーズ選択",
                        show_label=False,
                        elem_id="pose_gallery",
                        columns=4,
                        rows=6,
                        height=500,
                        allow_preview=False,
                        object_fit="contain",
                        elem_classes=["gallery-container"]
                    )
                
                # 詳細設定
                with gr.Accordion("🔧 詳細設定", open=False):
                    # 生成する画像の数
                    num_images = gr.Slider(
                        minimum=1, 
                        maximum=4, 
                        value=1, 
                        step=1, 
                        label="生成する画像の数"
                    )
                    
                    # ネガティブプロンプト
                user_negative_prompt = gr.Textbox(
                        label="ネガティブプロンプト（任意）",
                        placeholder="例：blurry, low quality, bad anatomy",
                    lines=2
                )
                
                    # LoRA強度
                lora_scale = gr.Slider(
                    minimum=0.1, 
                    maximum=1.0, 
                    value=0.8, 
                    step=0.1, 
                    label="LoRA強度"
                )
                
                    # ControlNet強度
                controlnet_scale = gr.Slider(
                    minimum=0.1, 
                    maximum=1.5, 
                        value=1.2, 
                    step=0.1, 
                    label="ControlNet強度（ポーズ制御）"
                )
                
                btn = gr.Button("🚀 画像生成", variant="primary", size="lg")
                
            with gr.Column():
                # 生成された画像
                gr.Markdown("## 🖼️ 生成された画像")
                gallery = gr.Gallery(label="生成された画像")
        
        # LoRA選択のイベントハンドラー
        def on_lora_select(evt: gr.SelectData):
            """LoRA選択時のイベントハンドラー"""
            # 新しいレイアウトに対応（2列×3行）
            # インデックス: 0=none(1行1列), 1=vector(1行2列), 2=ink(2行1列), 3=pastel(2行2列), 4=clay(3行1列)
            lora_options = ["none", "vector", "ink", "pastel", "clay"]
            lora_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
            
            if evt.index is not None and 0 <= evt.index < len(lora_options):
                selected_lora_name = lora_options[evt.index]
                selected_color = lora_colors[evt.index]
                selected_image = create_placeholder_image(selected_color, selected_lora_name.capitalize())
                lora_descriptions = {
                    "none": "シンプルな線画スタイル（LoRAなし）",
                    "vector": "フラットベクターイラスト（ミニマル、太い線、ソリッドカラー）",
                    "ink": "モノクロ線画（インク画風、白黒、クリーンな輪郭）",
                    "pastel": "パステル風イラスト（太い黒線、ソフトパステル色、軽い陰影）",
                    "clay": "3Dクレイ風（プラスチシン質感、丸みのある形状、明るい色）"
                }
                description = lora_descriptions.get(selected_lora_name, "不明なスタイル")
                return selected_lora_name, f"選択されたスタイル: {selected_lora_name} - {description}", selected_image
            return "none", "スタイルを選択してください", None
        
        # ポーズ選択のイベントハンドラー
        def on_pose_select(evt: gr.SelectData):
            """ポーズ選択時のイベントハンドラー"""
            if evt.index is not None:
                pose_files = pipeline.get_available_poses()
                if 0 <= evt.index < len(pose_files):
                    selected_pose_file = pose_files[evt.index]
                    pipeline.select_pose(selected_pose_file)
                    # ポーズ画像のパスを取得
                    pose_path = pipeline.get_pose_image_path(selected_pose_file)
                    return selected_pose_file, "選択されたポーズ", pose_path
            return None, "ポーズを選択してください（任意）", None
        
        # LoRAギャラリーのクリックイベント
        lora_gallery.select(
            fn=on_lora_select,
            outputs=[selected_lora, lora_info, selected_style_image]
        )
        
        # ポーズギャラリーのクリックイベント
        pose_gallery.select(
            fn=on_pose_select,
            outputs=[selected_pose, pose_info, selected_pose_image]
        )
        
        # カラフルなプレースホルダー画像を生成する関数
        def create_placeholder_image(color, text, size=(200, 200)):
            """カラフルなプレースホルダー画像を生成"""
            from PIL import Image, ImageDraw, ImageFont
            import os
            
            # 画像を作成
            img = Image.new('RGB', size, color)
            draw = ImageDraw.Draw(img)
            
            # フォントを設定（Colab環境対応）
            try:
                # Colab環境でのフォントパス
                font_paths = [
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                    "/System/Library/Fonts/Arial.ttf",  # macOS
                    "C:/Windows/Fonts/arial.ttf"  # Windows
                ]
                font = None
                for font_path in font_paths:
                    try:
                        font = ImageFont.truetype(font_path, 24)
                        break
                    except:
                        continue
                if font is None:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()
            
            # テキストを中央に配置
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (size[0] - text_width) // 2
            y = (size[1] - text_height) // 2
            
            # テキストを描画
            draw.text((x, y), text, fill='white', font=font)
            
            # 一時ファイルに保存（Colab環境対応）
            import tempfile
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"lora_{text.lower()}.png")
            img.save(temp_path)
            return temp_path
        
        # LoRAギャラリーの初期化
        def load_lora_gallery():
            """LoRAギャラリーを初期化"""
            # ローカルでプレースホルダー画像を生成
            lora_images = [
                create_placeholder_image('#FF6B6B', 'None'),    # 1行目1列目
                create_placeholder_image('#4ECDC4', 'Vector'),  # 1行目2列目
                create_placeholder_image('#45B7D1', 'Ink'),     # 2行目1列目
                create_placeholder_image('#96CEB4', 'Pastel'),  # 2行目2列目
                create_placeholder_image('#FFEAA7', 'Clay')     # 3行目1列目
            ]
            return lora_images
        
        # ポーズギャラリーの初期化
        def load_pose_gallery():
            """ポーズギャラリーを初期化"""
            pose_files = pipeline.get_available_poses()
            pose_images = []
            for pose_file in pose_files:
                pose_path = os.path.join(pipeline.pose_dir, pose_file)
                if os.path.exists(pose_path):
                    pose_images.append(pose_path)
            return pose_images
        
        # ページ読み込み時にギャラリーを初期化
        demo.load(
            fn=lambda: (load_lora_gallery(), load_pose_gallery(), "none", "スタイルを選択してください", None),
            outputs=[lora_gallery, pose_gallery, selected_lora, lora_info, selected_style_image]
        )
        
        btn.click(
            fn=pipeline.generate_images,
            inputs=[user_prompt, num_images, user_negative_prompt, selected_lora, lora_scale, controlnet_scale, selected_pose],
            outputs=[gallery]
        )
    
    return demo

def main():
    # パイプラインの初期化
    pipeline = ImageGenerationPipeline()
    
    # UIの作成と起動
    demo = create_ui(pipeline)
    demo.launch(share=True)  # share=Trueでリンクを生成

if __name__ == "__main__":
    main()
