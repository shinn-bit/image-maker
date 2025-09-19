/**
 * カスタムギャラリーのJavaScript
 * LoRAとポーズ選択用のインタラクティブなギャラリー
 */

class LoraGallery {
    constructor(containerId, hiddenInputId) {
        this.container = document.getElementById(containerId);
        this.hiddenInput = document.getElementById(hiddenInputId);
        this.selectedValue = 'none';
        this.isInitialized = false;
        
        if (this.container && this.hiddenInput) {
            this.init();
        } else {
            console.warn(`⚠️ ギャラリーの初期化に失敗: container=${containerId}, input=${hiddenInputId}`);
        }
    }
    
    init() {
        console.log(`🎨 ギャラリー初期化開始: ${this.container.id}`);
        console.log(`コンテナ要素:`, this.container);
        console.log(`隠しRadio要素:`, this.hiddenInput);
        
        this.attachEventListeners();
        this.setInitialSelection();
        this.isInitialized = true;
        console.log(`✅ ギャラリー初期化完了: ${this.container.id}`);
    }
    
    attachEventListeners() {
        const galleryItems = this.container.querySelectorAll('.gallery-item');
        console.log(`📋 ギャラリーアイテム数: ${galleryItems.length}`);
        console.log(`ギャラリーアイテム詳細:`, galleryItems);
        
        galleryItems.forEach((item, index) => {
            console.log(`🔧 アイテム${index}設定中:`, item);
            console.log(`データ値:`, item.dataset.value);
            
            // クリックイベント
            item.addEventListener('click', (e) => {
                e.preventDefault();
                console.log(`🖱️ アイテムクリック: ${item.dataset.value}`);
                console.log(`クリックイベント詳細:`, e);
                this.selectItem(item);
            });
            
            // キーボードアクセシビリティ
            item.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    console.log(`⌨️ キーボード選択: ${item.dataset.value}`);
                    this.selectItem(item);
                }
            });
            
            // タブインデックスを設定
            item.setAttribute('tabindex', '0');
            item.setAttribute('role', 'radio');
            item.setAttribute('aria-checked', 'false');
            
            console.log(`✅ イベントリスナー設定完了: ${item.dataset.value}`);
        });
        
        console.log(`🎯 全イベントリスナー設定完了: ${galleryItems.length}個`);
    }
    
    selectItem(item) {
        if (!item || !item.dataset.value) {
            console.warn('⚠️ 無効なアイテムが選択されました');
            return;
        }
        
        console.log(`🎯 アイテム選択開始: ${item.dataset.value}`);
        
        // 前の選択を解除
        this.container.querySelectorAll('.gallery-item').forEach(i => {
            i.classList.remove('selected');
            i.setAttribute('aria-checked', 'false');
        });
        
        // 新しい選択を適用
        item.classList.add('selected');
        item.setAttribute('aria-checked', 'true');
        
        // 値を更新
        this.selectedValue = item.dataset.value;
        this.hiddenInput.value = this.selectedValue;
        
        // Gradioのイベントをトリガー
        this.triggerGradioEvent();
        
        // カスタムイベントも発火
        this.triggerCustomEvent();
        
        console.log(`✅ アイテム選択完了: ${this.selectedValue}`);
    }
    
    triggerGradioEvent() {
        // 隠しRadioコンポーネントの値を更新
        this.hiddenInput.value = this.selectedValue;
        
        // すべてのRadioボタンの選択状態を更新
        const radioButtons = document.querySelectorAll(`input[name="${this.hiddenInput.name}"]`);
        radioButtons.forEach(radio => {
            radio.checked = (radio.value === this.selectedValue);
        });
        
        // Gradioのchangeイベントをトリガー
        const changeEvent = new Event('change', { 
            bubbles: true, 
            cancelable: true 
        });
        this.hiddenInput.dispatchEvent(changeEvent);
        
        // inputイベントもトリガー（Gradioの一部バージョンで必要）
        const inputEvent = new Event('input', { 
            bubbles: true, 
            cancelable: true 
        });
        this.hiddenInput.dispatchEvent(inputEvent);
        
        // カスタムイベントも発火
        const customEvent = new CustomEvent('gradio-change', {
            detail: { value: this.selectedValue },
            bubbles: true
        });
        this.hiddenInput.dispatchEvent(customEvent);
        
        console.log(`🔄 Gradioイベント発火: ${this.selectedValue}`);
    }
    
    triggerCustomEvent() {
        // カスタムイベントを発火
        const customEvent = new CustomEvent('lora-selected', {
            detail: { 
                value: this.selectedValue,
                timestamp: Date.now()
            },
            bubbles: true
        });
        this.container.dispatchEvent(customEvent);
        
        console.log(`📡 カスタムイベント発火: ${this.selectedValue}`);
    }
    
    setInitialSelection() {
        // デフォルト選択を設定
        const defaultItem = this.container.querySelector('.gallery-item[data-value="none"]');
        if (defaultItem) {
            this.selectItem(defaultItem);
            console.log(`🎯 デフォルト選択設定: none`);
        } else {
            // noneがない場合は最初のアイテムを選択
            const firstItem = this.container.querySelector('.gallery-item');
            if (firstItem) {
                this.selectItem(firstItem);
                console.log(`🎯 最初のアイテムを選択: ${firstItem.dataset.value}`);
            }
        }
    }
    
    getSelectedValue() {
        return this.selectedValue;
    }
    
    setSelectedValue(value) {
        const item = this.container.querySelector(`.gallery-item[data-value="${value}"]`);
        if (item) {
            this.selectItem(item);
            return true;
        } else {
            console.warn(`⚠️ 指定された値が見つかりません: ${value}`);
            return false;
        }
    }
    
    // 外部からの選択変更用メソッド
    updateSelection(value) {
        console.log(`🔄 外部からの選択更新: ${value}`);
        this.setSelectedValue(value);
    }
}

// ポーズギャラリー用のクラス（LoRAギャラリーと同じ機能）
class PoseGallery extends LoraGallery {
    constructor(containerId, hiddenInputId) {
        super(containerId, hiddenInputId);
        console.log(`🕺 ポーズギャラリー初期化: ${containerId}`);
    }
    
    setInitialSelection() {
        // ポーズの場合は"none"をデフォルト選択
        const defaultItem = this.container.querySelector('.gallery-item[data-value="none"]');
        if (defaultItem) {
            this.selectItem(defaultItem);
            console.log(`🎯 ポーズデフォルト選択設定: none`);
        } else {
            // noneがない場合は最初のアイテムを選択
            const firstItem = this.container.querySelector('.gallery-item');
            if (firstItem) {
                this.selectItem(firstItem);
                console.log(`🎯 ポーズ最初のアイテムを選択: ${firstItem.dataset.value}`);
            }
        }
    }
}

// グローバル関数として公開
window.LoraGallery = LoraGallery;
window.PoseGallery = PoseGallery;

// デバッグ用のグローバル関数
window.debugGallery = function() {
    console.log('🔍 デバッグ情報:');
    console.log('LoRAギャラリー:', window.loraGallery);
    console.log('ポーズギャラリー:', window.poseGallery);
    
    if (window.loraGallery) {
        console.log('選択されたLoRA:', window.loraGallery.getSelectedValue());
    }
    
    if (window.poseGallery) {
        console.log('選択されたポーズ:', window.poseGallery.getSelectedValue());
    }
    
    // DOM要素の確認
    console.log('LoRAコンテナ:', document.getElementById('lora-gallery-container'));
    console.log('LoRA隠しRadio:', document.getElementById('hidden-lora-radio'));
    console.log('ポーズコンテナ:', document.getElementById('pose-gallery-container'));
    console.log('ポーズ隠しRadio:', document.getElementById('hidden-pose-radio'));
    
    // すべてのRadioボタンを確認
    const allRadios = document.querySelectorAll('input[type="radio"]');
    console.log('すべてのRadioボタン:', allRadios);
    
    // ギャラリーアイテムを確認
    const loraItems = document.querySelectorAll('.gallery-item[data-value]');
    console.log('LoRAギャラリーアイテム:', loraItems);
};

// ギャラリー初期化関数
function initializeGalleries() {
    console.log('🚀 ギャラリー初期化開始');
    console.log('現在の時刻:', new Date().toISOString());
    
    // DOM要素の詳細確認
    console.log('🔍 DOM要素の確認:');
    console.log('document.readyState:', document.readyState);
    console.log('window.gradio:', window.gradio);
    
    // LoRAギャラリーの初期化
    const loraContainer = document.getElementById('lora-gallery-container');
    const loraInput = document.getElementById('hidden-lora-radio');
    
    console.log('LoRAコンテナ詳細:', loraContainer);
    console.log('LoRA隠しRadio詳細:', loraInput);
    
    if (loraContainer && loraInput) {
        console.log('✅ LoRA要素が見つかりました');
        try {
            window.loraGallery = new LoraGallery('lora-gallery-container', 'hidden-lora-radio');
            console.log('✅ LoRAギャラリー初期化完了');
        } catch (error) {
            console.error('❌ LoRAギャラリー初期化エラー:', error);
        }
    } else {
        console.warn('⚠️ LoRAギャラリーの要素が見つかりません');
        console.log('loraContainer:', loraContainer);
        console.log('loraInput:', loraInput);
        
        // 代替要素を探す
        const allLoraElements = document.querySelectorAll('[id*="lora"]');
        console.log('LoRA関連要素:', allLoraElements);
    }
    
    // ポーズギャラリーの初期化
    const poseContainer = document.getElementById('pose-gallery-container');
    const poseInput = document.getElementById('hidden-pose-radio');
    
    console.log('ポーズコンテナ詳細:', poseContainer);
    console.log('ポーズ隠しRadio詳細:', poseInput);
    
    if (poseContainer && poseInput) {
        console.log('✅ ポーズ要素が見つかりました');
        try {
            window.poseGallery = new PoseGallery('pose-gallery-container', 'hidden-pose-radio');
            console.log('✅ ポーズギャラリー初期化完了');
        } catch (error) {
            console.error('❌ ポーズギャラリー初期化エラー:', error);
        }
    } else {
        console.warn('⚠️ ポーズギャラリーの要素が見つかりません');
        console.log('poseContainer:', poseContainer);
        console.log('poseInput:', poseInput);
        
        // 代替要素を探す
        const allPoseElements = document.querySelectorAll('[id*="pose"]');
        console.log('ポーズ関連要素:', allPoseElements);
    }
    
    // グローバルイベントリスナー
    document.addEventListener('lora-selected', function(e) {
        console.log(`🎨 LoRA選択イベント受信: ${e.detail.value}`);
    });
    
    document.addEventListener('pose-selected', function(e) {
        console.log(`🕺 ポーズ選択イベント受信: ${e.detail.value}`);
    });
    
    // クリックイベントのテスト
    document.addEventListener('click', function(e) {
        if (e.target.closest('.gallery-item')) {
            console.log('🖱️ ギャラリーアイテムがクリックされました:', e.target.closest('.gallery-item'));
        }
    });
    
    console.log('🎉 全ギャラリー初期化完了');
    
    // デバッグ関数を呼び出し
    setTimeout(() => {
        window.debugGallery();
    }, 1000);
}

// ページ読み込み時に自動初期化
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 ページ読み込み完了');
    // 少し遅延させてGradioの初期化を待つ
    setTimeout(initializeGalleries, 1000);
});

// Gradioの初期化完了を待つ
if (window.gradio) {
    window.gradio.ready(initializeGalleries);
} else {
    // Gradioが利用できない場合は通常の初期化
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(initializeGalleries, 2000);
    });
}

// 最も基本的なテスト
console.log('🚀 JavaScriptファイルが読み込まれました！');
alert('JavaScriptファイルが読み込まれました！');

// エラーハンドリング
window.addEventListener('error', function(e) {
    console.error('❌ JavaScriptエラー:', e.error);
    alert('JavaScriptエラー: ' + e.error);
});

// より詳細な初期化デバッグ
function debugInitialization() {
    console.log('🔍 初期化デバッグ開始');
    console.log('document.readyState:', document.readyState);
    console.log('window.gradio:', window.gradio);
    console.log('window.location:', window.location.href);
    
    // すべての要素を確認
    const allElements = document.querySelectorAll('*');
    console.log('全要素数:', allElements.length);
    
    // ギャラリー関連要素を探す
    const loraContainer = document.getElementById('lora-gallery-container');
    const poseContainer = document.getElementById('pose-gallery-container');
    const loraRadio = document.getElementById('hidden-lora-radio');
    const poseRadio = document.getElementById('hidden-pose-radio');
    
    console.log('LoRAコンテナ:', loraContainer);
    console.log('ポーズコンテナ:', poseContainer);
    console.log('LoRA隠しRadio:', loraRadio);
    console.log('ポーズ隠しRadio:', poseRadio);
    
    // ギャラリーアイテムを確認
    if (loraContainer) {
        const loraItems = loraContainer.querySelectorAll('.gallery-item');
        console.log('LoRAギャラリーアイテム数:', loraItems.length);
        loraItems.forEach((item, index) => {
            console.log(`LoRAアイテム${index}:`, item, 'data-value:', item.dataset.value);
        });
    }
    
    if (poseContainer) {
        const poseItems = poseContainer.querySelectorAll('.gallery-item');
        console.log('ポーズギャラリーアイテム数:', poseItems.length);
        poseItems.forEach((item, index) => {
            console.log(`ポーズアイテム${index}:`, item, 'data-value:', item.dataset.value);
        });
    }
}

// シンプルなクリックテスト
function addSimpleClickTest() {
    console.log('🧪 シンプルクリックテスト開始');
    
    // すべての要素にクリックイベントを追加
    document.addEventListener('click', function(e) {
        console.log('🖱️ 全要素クリック検出:', e.target);
        console.log('クリックされた要素のクラス:', e.target.className);
        console.log('クリックされた要素のID:', e.target.id);
        console.log('クリックされた要素のタグ:', e.target.tagName);
        
        if (e.target.closest('.gallery-item')) {
            console.log('🎯 ギャラリーアイテムがクリックされました！');
            const item = e.target.closest('.gallery-item');
            console.log('アイテム詳細:', item);
            console.log('アイテムのdata-value:', item.dataset.value);
            
            // 手動で選択を試行
            if (item.dataset.value) {
                console.log('🔧 手動選択を試行:', item.dataset.value);
                // 直接GradioのRadioボタンを更新
                const radioId = item.closest('#lora-gallery-container') ? 'hidden-lora-radio' : 'hidden-pose-radio';
                const radio = document.getElementById(radioId);
                if (radio) {
                    console.log('📻 Radioボタンが見つかりました:', radio);
                    radio.value = item.dataset.value;
                    radio.checked = true;
                    
                    // イベントを発火
                    const event = new Event('change', { bubbles: true });
                    radio.dispatchEvent(event);
                    console.log('✅ 手動イベント発火完了');
                } else {
                    console.log('❌ Radioボタンが見つかりません:', radioId);
                }
            }
        }
    });
    
    console.log('✅ シンプルクリックテスト設定完了');
}

// デバッグ用のグローバル関数
window.debugGallery = function() {
    console.log('🔍 ギャラリーデバッグ情報:');
    console.log('LoRAギャラリー:', window.loraGallery);
    console.log('ポーズギャラリー:', window.poseGallery);
    
    if (window.loraGallery) {
        console.log('選択されたLoRA:', window.loraGallery.getSelectedValue());
    }
    
    if (window.poseGallery) {
        console.log('選択されたポーズ:', window.poseGallery.getSelectedValue());
    }
    
    // 初期化デバッグも実行
    debugInitialization();
};

// ページ読み込み時に自動初期化
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 ページ読み込み完了');
    debugInitialization();
    addSimpleClickTest();
    // 少し遅延させてGradioの初期化を待つ
    setTimeout(initializeGalleries, 1000);
});

// Gradioの初期化を待つ
if (window.gradio) {
    console.log('🎯 Gradioが既に利用可能');
    setTimeout(initializeGalleries, 500);
} else {
    console.log('⏳ Gradioの初期化を待機中...');
    window.addEventListener('load', function() {
        console.log('🎯 ページ完全読み込み完了');
        debugInitialization();
        setTimeout(initializeGalleries, 1000);
    });
}
