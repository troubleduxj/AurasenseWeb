export interface SchemaFilterOption {
  label: string;
  value: string;
}

export interface SchemaFilterField {
  key: string;
  label: string;
  type?: "text" | "select";
  placeholder?: string;
  options?: SchemaFilterOption[];
  fullWidth?: boolean;
}
