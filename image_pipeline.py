"""
画像生成パイプラインのコア機能
"""
import os
import hashlib
import logging
import torch
import gc
from PIL import Image
from diffusers import StableDiffusionControlNetPipeline, ControlNetModel, EulerDiscreteScheduler
from diffusers import StableDiffusionPipeline

class ImageGenerationError(Exception):
    """画像生成関連のエラー"""
    pass

class ModelError(ImageGenerationError):
    """モデル関連のエラー"""
    pass

class ValidationError(ImageGenerationError):
    """入力値検証エラー"""
    pass

class ImageGenerationPipeline:
    """画像生成パイプライン（メモリ最適化版）"""
    
    def __init__(self, base_model="runwayml/stable-diffusion-v1-5", 
                 controlnet_model="lllyasviel/sd-controlnet-openpose",
                 pose_dir="processed_poses", device="auto"):
        """パイプラインの初期化"""
        # ログシステムを最初に初期化
        self._setup_logging()
        
        # デバイス設定
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        # モデル設定
        self.base_model = base_model
        self.controlnet_model = controlnet_model
        self.pose_dir = pose_dir
        
        # 遅延読み込み設定
        self._model_loaded = False
        self._pipe = None
        self._regular_pipe = None
        
        # キャッシュ設定
        self._cache = {}
        self._cache_max_size = 10
        
        # LoRAマネージャー
        self.lora_manager = None
        
        # ポーズ画像の読み込み
        self.available_poses = self._load_available_poses()
        
        self.logger.info("ImageGenerationPipeline初期化完了（遅延読み込みモード）")
        self.logger.info(f"利用可能なポーズ数: {len(self.available_poses)}")
    
    def _setup_logging(self):
        """ログシステムのセットアップ"""
        # 既存のハンドラーをクリア
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # ログディレクトリの作成
        os.makedirs("logs", exist_ok=True)
        
        # ログファイル名（日付付き）
        from datetime import datetime
        log_filename = f"logs/app_{datetime.now().strftime('%Y%m%d')}.log"
        
        # ログ設定
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),
                logging.StreamHandler()
            ],
            force=True
        )
        
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.info("ログシステムが初期化されました")
        self.logger.info(f"ログファイル: {log_filename}")
        self.logger.info(f"ログレベル: DEBUG")
        
        # ログ設定の確認
        self._check_logging_status()
    
    def _check_logging_status(self):
        """ログ設定の状態確認"""
        self.logger.info("=== ログ設定状態確認 ===")
        self.logger.info(f"ログレベル: {logging.getLevelName(self.logger.level)}")
        self.logger.info(f"ログハンドラー数: {len(self.logger.handlers)}")
        
        # 各レベルのテスト
        self.logger.debug("DEBUG レベルテスト")
        self.logger.info("INFO レベルテスト")
        self.logger.warning("WARNING レベルテスト")
        self.logger.error("ERROR レベルテスト")
        
        self.logger.info("=== ログ設定確認完了 ===")
    
    def _load_model_if_needed(self):
        """モデルの遅延読み込み"""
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
                pose_files.sort()
            self.logger.info(f"ポーズ画像を読み込みました: {len(pose_files)}枚")
            return pose_files
        except Exception as e:
            self.logger.error(f"ポーズ画像の読み込みでエラー: {e}")
            return []
    
    def get_available_poses(self):
        """利用可能なポーズ画像のリストを取得"""
        return self.available_poses
    
    def get_pose_image_path(self, pose_file):
        """ポーズ画像のパスを取得"""
        return os.path.join(self.pose_dir, pose_file)
    
    def _check_system_resources(self):
        """システムリソースの確認"""
        try:
            if self.device == "cuda":
                # GPUメモリの確認
                if torch.cuda.is_available():
                    gpu_memory = torch.cuda.get_device_properties(0).total_memory
                    gpu_allocated = torch.cuda.memory_allocated(0)
                    gpu_free = gpu_memory - gpu_allocated
                    
                    # 最低2GBの空きメモリが必要
                    if gpu_free < 2 * 1024**3:
                        self.logger.warning(f"GPUメモリが不足しています: {gpu_free / 1024**3:.1f}GB")
                        return False
            return True
        except Exception as e:
            self.logger.error(f"システムリソース確認でエラー: {e}")
            return False
    
    def _get_memory_usage(self):
        """メモリ使用量の取得"""
        try:
            import psutil
            memory_info = {
                'system': {
                    'total': psutil.virtual_memory().total,
                    'used': psutil.virtual_memory().used,
                    'used_percent': psutil.virtual_memory().percent
                }
            }
            
            if self.device == "cuda" and torch.cuda.is_available():
                memory_info['gpu'] = {
                    'total': torch.cuda.get_device_properties(0).total_memory,
                    'allocated': torch.cuda.memory_allocated(0),
                    'cached': torch.cuda.memory_reserved(0)
                }
            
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
                self.logger.error("Unexpected output format from pipeline")
                return None
                
        except Exception as e:
            self.logger.error(f"Unexpected error in single image generation: {e}")
            return None
    
    def _validate_inputs(self, user_prompt, num_images, selected_lora, lora_scale, controlnet_scale, image_size):
        """入力値の検証"""
        if not user_prompt or not user_prompt.strip():
            raise ValidationError("プロンプトが入力されていません")
        
        if num_images < 1 or num_images > 4:
            raise ValidationError("画像数は1-4の範囲で指定してください")
        
        if lora_scale < 0.1 or lora_scale > 1.0:
            raise ValidationError("LoRA強度は0.1-1.0の範囲で指定してください")
        
        if controlnet_scale < 0.1 or controlnet_scale > 1.5:
            raise ValidationError("ControlNet強度は0.1-1.5の範囲で指定してください")
    
    def _monitor_memory_usage(self, stage):
        """メモリ使用量の監視"""
        try:
            memory_info = self._get_memory_usage()
            if memory_info:
                system_percent = memory_info['system']['used_percent']
                self.logger.debug(f"[{stage}] メモリ使用量 - システム: {system_percent:.1f}%")
                
                if 'gpu' in memory_info:
                    gpu_allocated = memory_info['gpu']['allocated'] / 1024**3
                    gpu_total = memory_info['gpu']['total'] / 1024**3
                    self.logger.debug(f"[{stage}] メモリ使用量 - GPU: {gpu_allocated:.2f}GB/{gpu_total:.2f}GB")
        except Exception as e:
            self.logger.error(f"メモリ監視でエラー: {e}")
    
    def _optimize_image_processing(self, image):
        """画像処理の最適化"""
        try:
            # 画像サイズの最適化
            if image.size[0] > 1024 or image.size[1] > 1024:
                image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
                self.logger.debug("画像サイズを最適化しました")
            return image
        except Exception as e:
            self.logger.error(f"画像処理最適化でエラー: {e}")
            return image
    
    def generate_images(self, user_prompt, num_images=1, user_negative_prompt="", selected_lora="none", lora_scale=0.8, controlnet_scale=0.8, selected_pose=None):
        """画像生成の実行（メモリ最適化版）"""
        # 進捗ゲージの初期化
        import gradio as gr
        progress = gr.Progress()
        
        try:
            # メモリ監視開始
            self._monitor_memory_usage("generation_start")
            
            # システムリソースの確認
            if not self._check_system_resources():
                raise MemoryError("システムリソースが不足しています")
            
            # キャッシュキーを生成（画像数を含む）
            cache_key = self._generate_cache_key(user_prompt, selected_lora, lora_scale, controlnet_scale, "512x512", num_images)
            
            # キャッシュチェックをスキップ（常に再生成）
            self.logger.info("キャッシュチェックをスキップして再生成します")
            
            # 新しいLoRAの共通プロンプト
            default_prompts = {
                "none": "simple line art person, clean design, pure white background, solid white background, plain white backdrop, minimal style",
                "vector": "Flat vector illustration, minimalist style, bold solid colors, no shading, clean lines, plain background",
                "ink": "Black and white line art illustration, ink drawing style, monochrome, clean outlines, no shading, plain background",
                "pastel": "Illustration of bold black outlines with soft pastel fill colors, slightly detailed facial features, simple shading on hair and clothes, minimalist style, plain background",
                "clay": "3D clay illustration, soft plasticine texture, rounded shapes, bright solid colors, smooth shading, plain background"
            }
            
            # プロンプトの構築
            base_prompt = default_prompts.get(selected_lora, default_prompts["none"])
            final_prompt = f"{base_prompt}, {user_prompt}"
            final_negative = f"blurry, low quality, bad anatomy, {user_negative_prompt}".strip()
            
            # 入力値の検証
            self._validate_inputs(user_prompt, num_images, selected_lora, lora_scale, controlnet_scale, "512x512")
            
            self.logger.info(f"Image generation started - LoRA: {selected_lora}, Images: {num_images}, Size: 512x512")
            self.logger.debug(f"Parameters: prompt='{user_prompt[:50]}...', lora_scale={lora_scale}, controlnet_scale={controlnet_scale}")
            
            # 画像サイズの設定
            width, height = 512, 512
            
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
            if self.device == "cuda":
                torch.cuda.empty_cache()
                gc.collect()
                self.logger.debug("GPUメモリのクリーンアップを実行しました")
            
            # リソースのクリーンアップ
            self._cleanup_resources()
            
            self.logger.info(f"Generated {len(results)} images successfully")
            return results
            
        except ValidationError as e:
            self.logger.error(f"入力値検証エラー: {e}")
            return []
        except MemoryError as e:
            self.logger.error(f"メモリ不足エラー: {e}")
            # メモリクリーンアップ
            if self.device == "cuda":
                torch.cuda.empty_cache()
            gc.collect()
            return []
        except Exception as e:
            self.logger.error(f"予期しないエラー: {e}")
            return []
    
    def _cleanup_resources(self):
        """リソースのクリーンアップ"""
        try:
            start_time = time.time()
            initial_objects = len(gc.get_objects())
            
            # ガベージコレクション実行
            collected1 = gc.collect()
            time.sleep(0.1)
            collected2 = gc.collect()
            
            # メモリ使用量の確認
            memory_info = self._get_memory_usage()
            if memory_info:
                system_percent = memory_info['system']['used_percent']
                self.logger.debug(f"リソースクリーンアップ後のメモリ使用量: {system_percent:.1f}%")
            
            end_time = time.time()
            final_objects = len(gc.get_objects())
            
            self.logger.debug(f"ガベージコレクション 1: {collected1}オブジェクトを回収")
            self.logger.debug(f"ガベージコレクション 2: {collected2}オブジェクトを回収")
            self.logger.info(f"リソースクリーンアップ完了: -0.00GB解放, {end_time - start_time:.2f}秒")
            self.logger.debug("リソースのクリーンアップが完了しました")
            
        except Exception as e:
            self.logger.error(f"リソースクリーンアップでエラー: {e}")


