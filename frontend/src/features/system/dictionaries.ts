import {
  fetchSystemDictData,
  fetchSystemDictTypes,
  type SystemDictData,
} from "@/api/system/dictionaries";

export interface DictionaryOption<TValue extends string = string> {
  label: string;
  value: TValue;
  color?: string | null;
  description?: string | null;
  isDefault?: boolean;
}

export function createDictionaryLabelMap<TValue extends string = string>(
  options: Array<DictionaryOption<TValue>>,
): Record<string, string> {
  return Object.fromEntries(options.map((item) => [item.value, item.label]));
}

export async function loadDictionaryOptions<TValue extends string = string>(
  dictCode: string,
  fallbackOptions: Array<DictionaryOption<TValue>>,
): Promise<Array<DictionaryOption<TValue>>> {
  try {
    const dictTypes = await fetchSystemDictTypes({ enabled: true });
    const dictType = dictTypes.find((item) => item.code === dictCode);

    if (!dictType) {
      return fallbackOptions;
    }

    const dictData = await fetchSystemDictData({
      dict_type_id: dictType.id,
      enabled: true,
    });
    const normalized = normalizeDictionaryOptions<TValue>(dictData);
    return normalized.length > 0 ? normalized : fallbackOptions;
  } catch {
    return fallbackOptions;
  }
}

function normalizeDictionaryOptions<TValue extends string = string>(
  dictData: SystemDictData[],
): Array<DictionaryOption<TValue>> {
  return dictData.map((item) => ({
    label: item.label,
    value: item.value as TValue,
    color: item.color,
    description: item.description,
    isDefault: item.is_default,
  }));
}
