/**
 * 媒体组件导出
 */
export { default as RichTextEditor } from './RichTextEditor.vue';
export { default as ImageViewer } from './ImageViewer.vue';
export { default as VideoPlayer } from './VideoPlayer.vue';
export { default as FileUpload } from './FileUpload.vue';
export { default as QRCode } from './QRCode.vue';

// 媒体组件配置
export const MEDIA_COMPONENTS = [
  {
    type: 'rich-text-editor',
    name: '富文本编辑器',
    icon: 'DocumentTextOutline',
    category: 'media',
    defaultProps: {
      placeholder: '请输入内容...',
      showToolbar: true,
      showCount: false,
      minHeight: 200,
      outputFormat: 'html',
    },
  },
  {
    type: 'image-viewer',
    name: '图片查看器',
    icon: 'ImageOutline',
    category: 'media',
    defaultProps: {
      src: '',
      alt: '',
      fit: 'contain',
      lazy: false,
      previewable: true,
      downloadable: true,
      showToolbar: true,
    },
  },
  {
    type: 'video-player',
    name: '视频播放器',
    icon: 'VideocamOutline',
    category: 'media',
    defaultProps: {
      src: '',
      poster: '',
      autoplay: false,
      loop: false,
      muted: false,
      showControls: true,
    },
  },
  {
    type: 'file-upload',
    name: '文件上传',
    icon: 'CloudUploadOutline',
    category: 'media',
    defaultProps: {
      action: '/api/v2/upload',
      multiple: true,
      max: 10,
      maxSize: 10,
      accept: '*',
      drag: true,
      showFileList: true,
      buttonText: '上传文件',
    },
  },
  {
    type: 'qrcode',
    name: '二维码',
    icon: 'QrCodeOutline',
    category: 'media',
    defaultProps: {
      value: '',
      type: 'qrcode',
      size: 200,
      color: '#000000',
      backgroundColor: '#ffffff',
      errorCorrectionLevel: 'M',
      showToolbar: false,
    },
  },
  {
    type: 'barcode',
    name: '条形码',
    icon: 'BarcodeOutline',
    category: 'media',
    defaultProps: {
      value: '',
      type: 'barcode',
      size: 200,
      color: '#000000',
      backgroundColor: '#ffffff',
      barcodeFormat: 'CODE128',
      barcodeHeight: 80,
      displayValue: true,
    },
  },
];
