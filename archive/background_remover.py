import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
import cv2

class BackgroundRemover:
    def __init__(self, n_clusters=3):
        """
        背景除去クラス
        
        Args:
            n_clusters (int): k-meansクラスタリングのクラスター数（デフォルト: 3）
        """
        self.n_clusters = n_clusters
    
    def remove_background_kmeans(self, image):
        """
        k-meansクラスタリングを使用して背景を除去
        
        Args:
            image (PIL.Image): 入力画像
            
        Returns:
            PIL.Image: 背景が透明になった画像（RGBA形式）
        """
        try:
            # PIL画像をNumPy配列に変換
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image
            
            # RGB形式に変換
            if len(img_array.shape) == 3 and img_array.shape[2] == 4:
                img_array = img_array[:, :, :3]
            
            # ピクセルを2次元配列に変換
            pixels = img_array.reshape(-1, 3)
            
            # k-meansクラスタリング
            print(f"[BackgroundRemover] クラスタリング開始 (クラスター数: {self.n_clusters})")
            kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(pixels)
            
            # 各クラスターのピクセル数を計算
            cluster_counts = np.bincount(labels)
            print(f"[BackgroundRemover] クラスター別ピクセル数: {cluster_counts}")
            
            # 背景クラスを特定（より高度な方法）
            # 各クラスターの中心色を取得
            cluster_centers = kmeans.cluster_centers_
            
            # 背景クラスを特定（最も明るい色を背景とする）
            # 明度を計算（RGBの平均）
            brightness = np.mean(cluster_centers, axis=1)
            background_label = np.argmax(brightness)
            
            print(f"[BackgroundRemover] クラスター中心色: {cluster_centers}")
            print(f"[BackgroundRemover] クラスター明度: {brightness}")
            print(f"[BackgroundRemover] 背景クラスター: {background_label}")
            
            # マスクを作成（背景以外を前景とする）
            mask = labels != background_label
            
            # マスクを元の画像サイズに戻す
            mask = mask.reshape(img_array.shape[:2])
            
            # RGBA画像を作成
            rgba = np.zeros((*img_array.shape[:2], 4), dtype=np.uint8)
            rgba[:, :, :3] = img_array
            rgba[:, :, 3] = mask * 255
            
            # ノイズ除去（小さな領域を削除）
            rgba = self._remove_noise(rgba)
            
            result_image = Image.fromarray(rgba)
            
            # デバッグ情報を出力
            alpha_channel = np.array(result_image)[:, :, 3]
            foreground_pixels = np.sum(alpha_channel > 0)
            total_pixels = alpha_channel.size
            print(f"[BackgroundRemover] 前景ピクセル数: {foreground_pixels}/{total_pixels} ({foreground_pixels/total_pixels*100:.1f}%)")
            print(f"[BackgroundRemover] 背景除去完了")
            
            return result_image
            
        except Exception as e:
            print(f"[BackgroundRemover] エラー: {e}")
            return image
    
    def remove_background_color_based(self, image, target_color=None, tolerance=30):
        """
        色ベースの背景除去（特定の色を背景として除去）
        
        Args:
            image (PIL.Image): 入力画像
            target_color (tuple): 除去する背景色 (R, G, B)
            tolerance (int): 色の許容範囲
            
        Returns:
            PIL.Image: 背景が透明になった画像
        """
        try:
            # 画像をRGBAに変換
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            
            img_array = np.array(image)
            
            if target_color is None:
                # 画像の色分布を自動分析して背景色を特定
                target_color = self._auto_detect_background_color(img_array)
                print(f"[BackgroundRemover] 自動検出された背景色: {target_color}")
            
            # 色の距離を計算
            color_diff = np.sqrt(np.sum((img_array[:, :, :3] - target_color) ** 2, axis=2))
            
            # 動的な許容範囲の調整
            if tolerance == 30:  # デフォルト値の場合
                # 色の分布に基づいて許容範囲を自動調整
                color_diff_mean = np.mean(color_diff)
                color_diff_std = np.std(color_diff)
                dynamic_tolerance = min(max(color_diff_mean + color_diff_std, 20), 60)
                print(f"[BackgroundRemover] 動的許容範囲: {dynamic_tolerance:.1f} (平均: {color_diff_mean:.1f}, 標準偏差: {color_diff_std:.1f})")
                tolerance = dynamic_tolerance
            
            # マスクを作成
            mask = color_diff > tolerance
            
            # アルファチャンネルを更新
            img_array[:, :, 3] = mask * 255
            
            return Image.fromarray(img_array)
            
        except Exception as e:
            print(f"[BackgroundRemover] 色ベース除去エラー: {e}")
            return image
    
    def _remove_noise(self, rgba_image, min_area=100):
        """
        ノイズ除去（小さな領域を削除）
        
        Args:
            rgba_image (np.ndarray): RGBA画像配列
            min_area (int): 最小面積（これより小さい領域を削除）
            
        Returns:
            np.ndarray: ノイズ除去された画像
        """
        try:
            # アルファチャンネルを取得
            alpha = rgba_image[:, :, 3]
            
            # バイナリマスクを作成
            binary_mask = alpha > 127
            
            # 輪郭を検出
            contours, _ = cv2.findContours(
                binary_mask.astype(np.uint8), 
                cv2.RETR_EXTERNAL, 
                cv2.CHAIN_APPROX_SIMPLE
            )
            
            # 新しいマスクを作成
            new_mask = np.zeros_like(binary_mask)
            
            # 大きな輪郭のみを保持
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > min_area:
                    cv2.fillPoly(new_mask, [contour], True)
            
            # アルファチャンネルを更新
            rgba_image[:, :, 3] = new_mask * 255
            
            return rgba_image
            
        except Exception as e:
            print(f"[BackgroundRemover] ノイズ除去エラー: {e}")
            return rgba_image
    
    def _auto_detect_background_color(self, img_array):
        """
        画像の色分布を分析して背景色を自動検出
        
        Args:
            img_array (np.ndarray): 画像配列
            
        Returns:
            tuple: 検出された背景色 (R, G, B)
        """
        try:
            height, width = img_array.shape[:2]
            
            # 1. 端の部分をサンプリング（背景の可能性が高い）
            border_samples = []
            
            # 端のサンプリング領域を定義（より広い範囲）
            border_width = min(10, width // 10)  # 端の幅
            border_height = min(10, height // 10)  # 端の高さ
            
            # 上端
            border_samples.extend(img_array[:border_height, :, :3].reshape(-1, 3).tolist())
            # 下端
            border_samples.extend(img_array[height-border_height:, :, :3].reshape(-1, 3).tolist())
            # 左端
            border_samples.extend(img_array[:, :border_width, :3].reshape(-1, 3).tolist())
            # 右端
            border_samples.extend(img_array[:, width-border_width:, :3].reshape(-1, 3).tolist())
            
            border_samples = np.array(border_samples)
            
            # 2. 中心部分もサンプリング（前景との比較用）
            center_x_start = width // 4
            center_x_end = 3 * width // 4
            center_y_start = height // 4
            center_y_end = 3 * height // 4
            
            center_samples = img_array[center_y_start:center_y_end, center_x_start:center_x_end, :3].reshape(-1, 3)
            
            # 3. 色の統計を計算
            border_mean = np.mean(border_samples, axis=0)
            border_std = np.std(border_samples, axis=0)
            center_mean = np.mean(center_samples, axis=0)
            
            print(f"[BackgroundRemover] 端の色統計 - 平均: {border_mean}, 標準偏差: {border_std}")
            print(f"[BackgroundRemover] 中心の色統計 - 平均: {center_mean}")
            
            # 4. 最も頻出する色を検出（ヒストグラム分析）
            from collections import Counter
            
            # 色を離散化してカウント（より細かい量子化）
            quantized_colors = []
            for color in border_samples:
                # 色を16ビットに量子化（より細かい色分け）
                quantized = tuple((color // 16) * 16)
                quantized_colors.append(quantized)
            
            color_counts = Counter(quantized_colors)
            
            # 上位3つの色を取得
            top_colors = color_counts.most_common(3)
            print(f"[BackgroundRemover] 上位3つの色: {top_colors}")
            
            # 5. 背景色の選択（最も頻出し、かつ中心部分と異なる色）
            best_background_color = None
            best_score = 0
            
            for color, count in top_colors:
                # 色の頻度スコア
                frequency_score = count / len(border_samples)
                
                # 中心部分との違いスコア
                color_diff = np.sqrt(np.sum((np.array(color) - center_mean) ** 2))
                difference_score = min(color_diff / 255.0, 1.0)  # 0-1に正規化
                
                # 総合スコア（頻度 + 違い）
                total_score = frequency_score * 0.7 + difference_score * 0.3
                
                if total_score > best_score:
                    best_score = total_score
                    best_background_color = color
            
            print(f"[BackgroundRemover] 選択された背景色: {best_background_color} (スコア: {best_score:.3f})")
            
            return best_background_color
            
        except Exception as e:
            print(f"[BackgroundRemover] 背景色自動検出エラー: {e}")
            # エラーの場合は画像全体の平均色を返す
            return tuple(np.mean(img_array[:, :, :3], axis=(0, 1)).astype(int))
    
    def remove_background_advanced(self, image, method='kmeans'):
        """
        高度な背景除去（複数の方法を組み合わせ）
        
        Args:
            image (PIL.Image): 入力画像
            method (str): 使用する方法 ('kmeans', 'color', 'hybrid')
            
        Returns:
            PIL.Image: 背景が透明になった画像
        """
        if method == 'kmeans':
            return self.remove_background_kmeans(image)
        elif method == 'color':
            return self.remove_background_color_based(image)
        elif method == 'hybrid':
            # ハイブリッド方法：k-means + 色ベース
            result1 = self.remove_background_kmeans(image)
            result2 = self.remove_background_color_based(image)
            # より良い結果を選択（アルファチャンネルの非ゼロピクセル数で判定）
            alpha1 = np.array(result1)[:, :, 3]
            alpha2 = np.array(result2)[:, :, 3]
            if np.sum(alpha1 > 0) > np.sum(alpha2 > 0):
                return result1
            else:
                return result2
        else:
            print(f"[BackgroundRemover] 未知の方法: {method}")
            return image
