<template>
  <div class="video-player" :class="{ 'is-fullscreen': isFullscreen }">
    <!-- 视频容器 -->
    <div ref="containerRef" class="video-container">
      <video
        ref="videoRef"
        :src="src"
        :poster="poster"
        :autoplay="autoplay"
        :loop="loop"
        :muted="muted"
        :preload="preload"
        class="video-element"
        @loadedmetadata="handleLoadedMetadata"
        @timeupdate="handleTimeUpdate"
        @play="handlePlay"
        @pause="handlePause"
        @ended="handleEnded"
        @error="handleError"
        @waiting="handleWaiting"
        @canplay="handleCanPlay"
      >
        <source v-for="source in sources" :key="source.src" :src="source.src" :type="source.type" />
        您的浏览器不支持视频播放
      </video>

      <!-- 加载中 -->
      <div v-if="loading" class="video-loading">
        <n-spin size="large" />
      </div>

      <!-- 错误提示 -->
      <div v-if="error" class="video-error">
        <n-icon size="48"><AlertCircleOutline /></n-icon>
        <span>视频加载失败</span>
      </div>

      <!-- 播放按钮覆盖层 -->
      <div v-if="!playing && !loading && !error" class="video-play-overlay" @click="togglePlay">
        <n-icon size="64"><PlayCircleOutline /></n-icon>
      </div>
    </div>

    <!-- 控制栏 -->
    <div v-if="showControls" class="video-controls">
      <!-- 进度条 -->
      <div class="progress-bar" @click="handleProgressClick">
        <div class="progress-buffered" :style="{ width: bufferedPercent + '%' }" />
        <div class="progress-played" :style="{ width: playedPercent + '%' }" />
        <div class="progress-handle" :style="{ left: playedPercent + '%' }" />
      </div>

      <!-- 控制按钮 -->
      <div class="controls-row">
        <div class="controls-left">
          <n-button text @click="togglePlay">
            <template #icon>
              <n-icon><component :is="playing ? PauseOutline : PlayOutline" /></n-icon>
            </template>
          </n-button>
          
          <n-button text @click="stop">
            <template #icon><n-icon><StopOutline /></n-icon></template>
          </n-button>

          <div class="volume-control">
            <n-button text @click="toggleMute">
              <template #icon>
                <n-icon><component :is="volumeIcon" /></n-icon>
              </template>
            </n-button>
            <n-slider
              v-model:value="volume"
              :min="0"
              :max="100"
              :step="1"
              class="volume-slider"
              @update:value="handleVolumeChange"
            />
          </div>

          <span class="time-display">
            {{ formatTime(currentTime) }} / {{ formatTime(duration) }}
          </span>
        </div>

        <div class="controls-right">
          <n-select
            v-model:value="playbackRate"
            :options="playbackRateOptions"
            size="tiny"
            class="rate-select"
            @update:value="handleRateChange"
          />
          
          <n-button text @click="toggleFullscreen">
            <template #icon>
              <n-icon><component :is="isFullscreen ? ContractOutline : ExpandOutline" /></n-icon>
            </template>
          </n-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue';
import {
  PlayOutline,
  PauseOutline,
  StopOutline,
  PlayCircleOutline,
  VolumeHighOutline,
  VolumeLowOutline,
  VolumeMuteOutline,
  VolumeOffOutline,
  ExpandOutline,
  ContractOutline,
  AlertCircleOutline,
} from '@vicons/ionicons5';

interface VideoSource {
  src: string;
  type: string;
}

interface Props {
  src?: string;
  sources?: VideoSource[];
  poster?: string;
  autoplay?: boolean;
  loop?: boolean;
  muted?: boolean;
  preload?: 'auto' | 'metadata' | 'none';
  showControls?: boolean;
  width?: string | number;
  height?: string | number;
}

const props = withDefaults(defineProps<Props>(), {
  src: '',
  sources: () => [],
  poster: '',
  autoplay: false,
  loop: false,
  muted: false,
  preload: 'metadata',
  showControls: true,
  width: '100%',
  height: 'auto',
});

const emit = defineEmits<{
  (e: 'play'): void;
  (e: 'pause'): void;
  (e: 'ended'): void;
  (e: 'error'): void;
  (e: 'timeupdate', time: number): void;
}>();

const containerRef = ref<HTMLElement>();
const videoRef = ref<HTMLVideoElement>();

const playing = ref(false);
const loading = ref(true);
const error = ref(false);
const currentTime = ref(0);
const duration = ref(0);
const buffered = ref(0);
const volume = ref(100);
const isMuted = ref(props.muted);
const isFullscreen = ref(false);
const playbackRate = ref(1);

const playbackRateOptions = [
  { label: '0.5x', value: 0.5 },
  { label: '0.75x', value: 0.75 },
  { label: '1x', value: 1 },
  { label: '1.25x', value: 1.25 },
  { label: '1.5x', value: 1.5 },
  { label: '2x', value: 2 },
];

const playedPercent = computed(() => {
  return duration.value ? (currentTime.value / duration.value) * 100 : 0;
});

const bufferedPercent = computed(() => {
  return duration.value ? (buffered.value / duration.value) * 100 : 0;
});

const volumeIcon = computed(() => {
  if (isMuted.value || volume.value === 0) return VolumeOffOutline;
  if (volume.value < 30) return VolumeMuteOutline;
  if (volume.value < 70) return VolumeLowOutline;
  return VolumeHighOutline;
});

// 格式化时间
function formatTime(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

// 播放控制
function togglePlay() {
  if (!videoRef.value) return;
  if (playing.value) {
    videoRef.value.pause();
  } else {
    videoRef.value.play();
  }
}

function stop() {
  if (!videoRef.value) return;
  videoRef.value.pause();
  videoRef.value.currentTime = 0;
}

function toggleMute() {
  if (!videoRef.value) return;
  isMuted.value = !isMuted.value;
  videoRef.value.muted = isMuted.value;
}

function handleVolumeChange(val: number) {
  if (!videoRef.value) return;
  videoRef.value.volume = val / 100;
  if (val > 0 && isMuted.value) {
    isMuted.value = false;
    videoRef.value.muted = false;
  }
}

function handleRateChange(rate: number) {
  if (!videoRef.value) return;
  videoRef.value.playbackRate = rate;
}

function handleProgressClick(e: MouseEvent) {
  if (!videoRef.value) return;
  const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
  const percent = (e.clientX - rect.left) / rect.width;
  videoRef.value.currentTime = percent * duration.value;
}

// 全屏控制
function toggleFullscreen() {
  if (!containerRef.value) return;
  
  if (isFullscreen.value) {
    document.exitFullscreen?.();
  } else {
    containerRef.value.requestFullscreen?.();
  }
}

function handleFullscreenChange() {
  isFullscreen.value = !!document.fullscreenElement;
}

// 事件处理
function handleLoadedMetadata() {
  if (!videoRef.value) return;
  duration.value = videoRef.value.duration;
  loading.value = false;
}

function handleTimeUpdate() {
  if (!videoRef.value) return;
  currentTime.value = videoRef.value.currentTime;
  
  // 更新缓冲进度
  if (videoRef.value.buffered.length > 0) {
    buffered.value = videoRef.value.buffered.end(videoRef.value.buffered.length - 1);
  }
  
  emit('timeupdate', currentTime.value);
}

function handlePlay() {
  playing.value = true;
  emit('play');
}

function handlePause() {
  playing.value = false;
  emit('pause');
}

function handleEnded() {
  playing.value = false;
  emit('ended');
}

function handleError() {
  error.value = true;
  loading.value = false;
  emit('error');
}

function handleWaiting() {
  loading.value = true;
}

function handleCanPlay() {
  loading.value = false;
}

onMounted(() => {
  document.addEventListener('fullscreenchange', handleFullscreenChange);
});

onUnmounted(() => {
  document.removeEventListener('fullscreenchange', handleFullscreenChange);
});

// 暴露方法
defineExpose({
  play: () => videoRef.value?.play(),
  pause: () => videoRef.value?.pause(),
  stop,
  seek: (time: number) => { if (videoRef.value) videoRef.value.currentTime = time; },
  setVolume: (vol: number) => { volume.value = vol; handleVolumeChange(vol); },
  toggleFullscreen,
});
</script>

<style scoped lang="scss">
.video-player {
  position: relative;
  background: #000;
  border-radius: 4px;
  overflow: hidden;

  &.is-fullscreen {
    position: fixed;
    inset: 0;
    z-index: 9999;
    border-radius: 0;
  }
}

.video-container {
  position: relative;
  width: 100%;
  padding-top: 56.25%; // 16:9 比例
}

.video-element {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-loading,
.video-error,
.video-play-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fff;
  background: rgba(0, 0, 0, 0.5);
}

.video-play-overlay {
  cursor: pointer;
  transition: background 0.3s;

  &:hover {
    background: rgba(0, 0, 0, 0.7);
  }
}

.video-controls {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 8px;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
}

.progress-bar {
  position: relative;
  height: 4px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
  cursor: pointer;
  margin-bottom: 8px;

  &:hover {
    height: 6px;
  }
}

.progress-buffered {
  position: absolute;
  height: 100%;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 2px;
}

.progress-played {
  position: absolute;
  height: 100%;
  background: var(--n-primary-color);
  border-radius: 2px;
}

.progress-handle {
  position: absolute;
  top: 50%;
  width: 12px;
  height: 12px;
  background: #fff;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: opacity 0.3s;
}

.progress-bar:hover .progress-handle {
  opacity: 1;
}

.controls-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #fff;
}

.controls-left,
.controls-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.volume-control {
  display: flex;
  align-items: center;
  gap: 4px;
}

.volume-slider {
  width: 60px;
}

.time-display {
  font-size: 12px;
  font-family: monospace;
}

.rate-select {
  width: 70px;
}
</style>
