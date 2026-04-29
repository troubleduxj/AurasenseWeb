/**
 * OKLCH 颜色空间色板生成器
 *
 * 基于 Björn Ottosson 的 OKLab/OKLCH 论文实现，提供感知均匀的色阶生成。
 * 保证不同色相在相同 lightness 下视觉明度一致，暗色模式转换自然。
 */

/* ── 类型 ── */

export interface ColorScale {
  50: string;
  100: string;
  200: string;
  300: string;
  400: string;
  500: string;
  600: string;
  700: string;
  800: string;
  900: string;
  950: string;
}

export interface Palette {
  primary: ColorScale;
  success: ColorScale;
  warning: ColorScale;
  danger: ColorScale;
  info: ColorScale;
}

export interface PaletteOptions {
  /** 主色色相 (0–360) */
  baseHue: number;
  /** 饱和度缩放系数 (0–1，默认 0.85) */
  saturationScale?: number;
  /** 是否暗色模式 */
  isDark?: boolean;
}

/* ── 矩阵定义 (OKLab/XYZ D65) ── */

// XYZ(D65) -> LMS 线性
const XYZ_TO_LMS: number[][] = [
  [0.8189330101, 0.3618667424, -0.1288597137],
  [0.0329845436, 0.9293118715, 0.0361456387],
  [0.0482003018, 0.2643662691, 0.633851707],
];

// LMS 线性 -> OKLab
const LMS_TO_OKLAB: number[][] = [
  [0.2104542553, 0.793617785, -0.0040720468],
  [1.9779984951, -2.428592205, 0.4505937099],
  [0.0259040371, 0.7827717662, -0.808675766],
];

// OKLab -> LMS 线性
const OKLAB_TO_LMS: number[][] = [
  [1.0, 0.3963377774, 0.2158037573],
  [1.0, -0.1055613458, -0.0638541728],
  [1.0, -0.0894841775, -1.291485548],
];

// LMS 线性 -> XYZ(D65)
const LMS_TO_XYZ: number[][] = [
  [1.2270138511, -0.5577992887, 0.281256149],
  [-0.0405801784, 1.1122568696, -0.0716766787],
  [-0.0763812845, -0.4214819784, 1.5861632204],
];

// XYZ(D65) -> Linear sRGB
const XYZ_TO_LINRGB: number[][] = [
  [3.2406, -1.5372, -0.4986],
  [-0.9689, 1.8758, 0.0415],
  [0.0557, -0.204, 1.057],
];

/* ── 矩阵运算 helper ── */

function matMul3x3Vec(m: number[][], v: number[]): number[] {
  return [
    m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
    m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
    m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
  ];
}

/* ── 核心转换 ── */

/** OKLCH -> OKLab */
function oklchToOklab(L: number, C: number, H: number): [number, number, number] {
  const hRad = (H * Math.PI) / 180;
  return [L, C * Math.cos(hRad), C * Math.sin(hRad)];
}

/** OKLab -> XYZ(D65) */
function oklabToXyz(lab: [number, number, number]): [number, number, number] {
  const lms_ = matMul3x3Vec(OKLAB_TO_LMS, lab);
  const lms = lms_.map((c) => c ** 3) as [number, number, number];
  return matMul3x3Vec(LMS_TO_XYZ, lms) as [number, number, number];
}

/** XYZ(D65) -> Linear sRGB */
function xyzToLinearRgb(xyz: [number, number, number]): [number, number, number] {
  return matMul3x3Vec(XYZ_TO_LINRGB, xyz) as [number, number, number];
}

/** Linear sRGB -> sRGB (gamma) */
function linearToSrgb(c: number): number {
  if (c <= 0.0031308) {
    return 12.92 * c;
  }
  return 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
}

/** OKLCH -> Hex */
function oklchToHex(L: number, C: number, H: number): string {
  const lab = oklchToOklab(L, C, H);
  const xyz = oklabToXyz(lab);
  const linRgb = xyzToLinearRgb(xyz);
  const srgb = linRgb.map(linearToSrgb);

  const [r, g, b] = srgb.map((c) => {
    const v = Math.round(Math.max(0, Math.min(1, c)) * 255);
    return v.toString(16).padStart(2, "0");
  });

  return `#${r}${g}${b}`.toUpperCase();
}

/** Hex -> sRGB */
function hexToRgb(hex: string): [number, number, number] {
  const clean = hex.replace("#", "");
  const bigint = parseInt(clean, 16);
  return [(bigint >> 16) & 255, (bigint >> 8) & 255, bigint & 255];
}

/** sRGB -> Linear sRGB */
function srgbToLinear(c: number): number {
  const s = c / 255;
  if (s <= 0.04045) {
    return s / 12.92;
  }
  return Math.pow((s + 0.055) / 1.055, 2.4);
}

/** Linear sRGB -> XYZ(D65) */
function linearRgbToXyz(lin: [number, number, number]): [number, number, number] {
  const m: number[][] = [
    [0.4124, 0.3576, 0.1805],
    [0.2126, 0.7152, 0.0722],
    [0.0193, 0.1192, 0.9505],
  ];
  return matMul3x3Vec(m, lin) as [number, number, number];
}

/** XYZ(D65) -> OKLab */
function xyzToOklab(xyz: [number, number, number]): [number, number, number] {
  const lms = matMul3x3Vec(XYZ_TO_LMS, xyz) as [number, number, number];
  const lms_ = lms.map((c) => (c >= 0 ? Math.cbrt(c) : -Math.cbrt(-c))) as [number, number, number];
  return matMul3x3Vec(LMS_TO_OKLAB, lms_) as [number, number, number];
}

/** OKLab -> OKLCH */
function oklabToOklch(lab: [number, number, number]): [number, number, number] {
  const [L, a, b] = lab;
  const C = Math.sqrt(a * a + b * b);
  let H = (Math.atan2(b, a) * 180) / Math.PI;
  if (H < 0) H += 360;
  return [L, C, H];
}

/** Hex -> OKLCH */
function hexToOklch(hex: string): [number, number, number] {
  const rgb = hexToRgb(hex);
  const linRgb = rgb.map(srgbToLinear) as [number, number, number];
  const xyz = linearRgbToXyz(linRgb);
  const lab = xyzToOklab(xyz);
  return oklabToOklch(lab);
}

/* ── 色阶生成 ── */

/**
 * 生成单个颜色的 50–950 色阶。
 *
 * 策略：
 * 1. 以 500 为锚点，通过 hue 推导其 L/C。
 * 2. 向两边展开时保持 hue 不变，只调整 L 和 C。
 * 3. 暗色模式下整体 lightness 降低，高阶更收敛。
 */
function generateColorScale(
  hue: number,
  targetLightness: number,
  targetChroma: number,
  isDark: boolean,
  saturationScale: number,
): ColorScale {
  // 应用饱和度缩放
  const C = targetChroma * saturationScale;

  // 色阶 lightness 曲线（基于 OKLCH 感知明度）
  // 这些系数经过校准，使工业蓝 primary[500] ≈ #2f6cae
  const lightSteps: Record<number, number> = isDark
    ? {
        50: 0.18,
        100: 0.22,
        200: 0.28,
        300: 0.36,
        400: 0.44,
        500: targetLightness,
        600: 0.62,
        700: 0.72,
        800: 0.82,
        900: 0.90,
        950: 0.96,
      }
    : {
        50: 0.97,
        100: 0.94,
        200: 0.89,
        300: 0.82,
        400: 0.72,
        500: targetLightness,
        600: 0.48,
        700: 0.40,
        800: 0.32,
        900: 0.24,
        950: 0.16,
      };

  // chroma 曲线：中间高两端低，避免过浅/过深时过于鲜艳
  const chromaSteps: Record<number, number> = {
    50: 0.03,
    100: 0.06,
    200: 0.10,
    300: 0.14,
    400: 0.18,
    500: 1.0,
    600: 0.92,
    700: 0.78,
    800: 0.62,
    900: 0.48,
    950: 0.30,
  };

  const scale = {} as ColorScale;
  const steps: Array<keyof ColorScale> = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950];

  for (const step of steps) {
    const L = lightSteps[step];
    const c = C * chromaSteps[step];
    scale[step] = oklchToHex(L, c, hue);
  }

  return scale;
}

/**
 * 根据主色色相生成完整调色板。
 *
 * 辅助色（success/warning/danger/info）的 hue 相对主色固定偏移，
 * 但 L/C 独立校准，保证各自语义下的可读性。
 */
export function generatePalette(options: PaletteOptions): Palette {
  const { baseHue, saturationScale = 0.85, isDark = false } = options;

  // 辅助色色相偏移
  const hues = {
    primary: baseHue,
    success: 145, // 绿色
    warning: 80, // 琥珀色
    danger: 25, // 红色
    info: 255, // 偏蓝的靛色
  };

  // 各语义色的目标 L/C（已在 OKLCH 空间中校准）
  const targets: Record<string, { L: number; C: number }> = {
    primary: { L: isDark ? 0.70 : 0.55, C: isDark ? 0.12 : 0.15 },
    success: { L: isDark ? 0.72 : 0.58, C: isDark ? 0.12 : 0.14 },
    warning: { L: isDark ? 0.74 : 0.62, C: isDark ? 0.13 : 0.16 },
    danger: { L: isDark ? 0.68 : 0.54, C: isDark ? 0.13 : 0.15 },
    info: { L: isDark ? 0.70 : 0.56, C: isDark ? 0.11 : 0.13 },
  };

  return {
    primary: generateColorScale(hues.primary, targets.primary.L, targets.primary.C, isDark, saturationScale),
    success: generateColorScale(hues.success, targets.success.L, targets.success.C, isDark, saturationScale),
    warning: generateColorScale(hues.warning, targets.warning.L, targets.warning.C, isDark, saturationScale),
    danger: generateColorScale(hues.danger, targets.danger.L, targets.danger.C, isDark, saturationScale),
    info: generateColorScale(hues.info, targets.info.L, targets.info.C, isDark, saturationScale),
  };
}

/**
 * 将 Palette 扁平化为 CSS 变量名 -> Hex 值的映射。
 *
 * 命名约定：
 *   --color-primary-50, --color-primary-100, ..., --color-primary-950
 *   --color-success-50, ...
 *   ...
 */
export function paletteToCssVars(palette: Palette): Record<string, string> {
  const vars: Record<string, string> = {};
  const tones: Array<keyof Palette> = ["primary", "success", "warning", "danger", "info"];

  for (const tone of tones) {
    const scale = palette[tone];
    const steps: Array<keyof ColorScale> = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950];
    for (const step of steps) {
      vars[`--color-${tone}-${step}`] = scale[step];
    }
  }

  return vars;
}

/**
 * 将 Hex 色值转换为 OKLCH 对象（用于校准和调试）。
 */
export function inspectHex(hex: string): { L: number; C: number; H: number } {
  const [L, C, H] = hexToOklch(hex);
  return { L, C, H };
}
