<template>
  <div class="number-flip-container" :style="containerStyle">
    <span v-if="prefix" class="number-prefix" :style="affixStyle">{{ prefix }}</span>
    
    <div class="number-digits">
      <template v-for="(digit, index) in displayDigits" :key="index">
        <!-- 分隔符 -->
        <span 
          v-if="digit.type === 'separator'" 
          class="number-separator"
          :style="separatorStyle"
        >
          {{ digit.value }}
        </span>
        
        <!-- 小数点 -->
        <span 
          v-else-if="digit.type === 'decimal'" 
          class="number-decimal"
          :style="digitStyle"
        >
          .
        </span>
        
        <!-- 数字 -->
        <div 
          v-else
          class="digit-wrapper"
          :style="digitWrapperStyle"
        >
          <div 
            class="digit-roller"
            :style="getDigitRollerStyle(digit.value)"
          >
            <span 
              v-for="n in 10" 
              :key="n" 
              class="digit-item"
              :style="digitStyle"
            >
              {{ n - 1 }}
            </span>
          </div>
        </div>
      </template>
    </div>
    
    <span v-if="suffix" class="number-suffix" :style="affixStyle">{{ suffix }}</span>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue';

interface DigitItem {
  type: 'digit' | 'separator' | 'decimal';
  value: string | number;
}

const props = withDefaults(defineProps<{
  // 数据配置
  value?: number;
  
  // 格式化配置
  decimals?: number;
  thousandsSeparator?: boolean;
  separator?: string;
  
  // 前缀后缀
  prefix?: string;
  suffix?: string;
  
  // 样式配置
  width?: string | number;
  height?: string | number;
  fontSize?: number;
  fontWeight?: number | string;
  color?: string;
  backgroundColor?: string;
  
  // 数字样式
  digitWidth?: number;
  digitHeight?: number;
  digitGap?: number;
  digitBorderRadius?: number;
  digitBackgroundColor?: string;
  
  // 动画配置
  animationDuration?: number;
  animationTimingFunction?: string;
  
  // 对齐
  align?: 'left' | 'center' | 'right';
}>(), {
  value: 0,
  decimals: 0,
  thousandsSeparator: true,
  separator: ',',
  fontSize: 32,
  fontWeight: 600,
  color: '#333',
  digitWidth: 36,
  digitHeight: 48,
  digitGap: 4,
  digitBorderRadius: 4,
  digitBackgroundColor: '#f5f5f5',
  animationDuration: 500,
  animationTimingFunction: 'ease-out',
  align: 'center'
});

// 当前显示值（用于动画）
const currentValue = ref(0);

// 格式化数字
const formatNumber = (num: number): string => {
  const fixed = num.toFixed(props.decimals);
  if (!props.thousandsSeparator) return fixed;
  
  const parts = fixed.split('.');
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, props.separator);
  return parts.join('.');
};

// 解析数字为数字项数组
const displayDigits = computed((): DigitItem[] => {
  const formatted = formatNumber(currentValue.value);
  const result: DigitItem[] = [];
  
  for (const char of formatted) {
    if (char === props.separator) {
      result.push({ type: 'separator', value: char });
    } else if (char === '.') {
      result.push({ type: 'decimal', value: '.' });
    } else {
      result.push({ type: 'digit', value: parseInt(char, 10) });
    }
  }
  
  return result;
});

// 容器样式
const containerStyle = computed(() => ({
  width: typeof props.width === 'number' ? `${props.width}px` : props.width,
  height: typeof props.height === 'number' ? `${props.height}px` : props.height,
  justifyContent: props.align === 'left' ? 'flex-start' : props.align === 'right' ? 'flex-end' : 'center'
}));

// 数字样式
const digitStyle = computed(() => ({
  fontSize: `${props.fontSize}px`,
  fontWeight: props.fontWeight,
  color: props.color,
  width: `${props.digitWidth}px`,
  height: `${props.digitHeight}px`,
  lineHeight: `${props.digitHeight}px`
}));

// 数字包装器样式
const digitWrapperStyle = computed(() => ({
  width: `${props.digitWidth}px`,
  height: `${props.digitHeight}px`,
  marginRight: `${props.digitGap}px`,
  borderRadius: `${props.digitBorderRadius}px`,
  backgroundColor: props.digitBackgroundColor
}));

// 分隔符样式
const separatorStyle = computed(() => ({
  fontSize: `${props.fontSize}px`,
  fontWeight: props.fontWeight,
  color: props.color,
  marginRight: `${props.digitGap}px`
}));

// 前缀后缀样式
const affixStyle = computed(() => ({
  fontSize: `${props.fontSize * 0.75}px`,
  fontWeight: props.fontWeight,
  color: props.color,
  marginRight: props.prefix ? `${props.digitGap * 2}px` : undefined,
  marginLeft: props.suffix ? `${props.digitGap * 2}px` : undefined
}));

// 获取数字滚动样式
const getDigitRollerStyle = (digit: number) => ({
  transform: `translateY(-${digit * props.digitHeight}px)`,
  transition: `transform ${props.animationDuration}ms ${props.animationTimingFunction}`
});

// 动画更新值
const animateValue = (from: number, to: number) => {
  const startTime = performance.now();
  const duration = props.animationDuration;
  
  const animate = (currentTime: number) => {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    
    // 使用 easeOutQuart 缓动函数
    const easeProgress = 1 - Math.pow(1 - progress, 4);
    
    currentValue.value = from + (to - from) * easeProgress;
    
    if (progress < 1) {
      requestAnimationFrame(animate);
    } else {
      currentValue.value = to;
    }
  };
  
  requestAnimationFrame(animate);
};

// 监听值变化
watch(() => props.value, (newVal, oldVal) => {
  animateValue(oldVal || 0, newVal);
}, { immediate: false });

// 初始化
onMounted(() => {
  currentValue.value = props.value;
});

// 暴露方法
defineExpose({
  currentValue,
  animateValue
});
</script>

<style scoped>
.number-flip-container {
  display: inline-flex;
  align-items: center;
}

.number-digits {
  display: flex;
  align-items: center;
}

.digit-wrapper {
  overflow: hidden;
  position: relative;
}

.digit-roller {
  display: flex;
  flex-direction: column;
}

.digit-item {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}

.number-separator {
  display: flex;
  align-items: center;
  justify-content: center;
}

.number-decimal {
  display: flex;
  align-items: center;
  justify-content: center;
}

.number-prefix,
.number-suffix {
  display: flex;
  align-items: center;
}
</style>
