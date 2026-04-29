export type SchemaScalarValue = string | number | boolean | null | undefined;

export type SchemaColumnAlign = "left" | "center" | "right";
export type SchemaActionButtonType = "ghost" | "primary" | "secondary" | "danger";
export type SchemaCatalogBadgeMode = "status" | "tag";

export interface SchemaAction<Item> {
  key: string;
  label: string;
  loadingLabel?: string;
  buttonType?: SchemaActionButtonType;
  visible?: (item: Item) => boolean;
  disabled?: (item: Item) => boolean;
  loading?: (item: Item) => boolean;
  onClick: (item: Item) => void | Promise<void>;
}

export interface SchemaTableColumn<Row> {
  key: string;
  label: string;
  kind?: "text" | "meta" | "status" | "tag" | "actions";
  value?: (row: Row) => SchemaScalarValue;
  meta?: (row: Row) => SchemaScalarValue;
  tone?: (row: Row) => string | null | undefined;
  emptyText?: string;
  strong?: boolean;
  align?: SchemaColumnAlign;
  width?: string;
  headerClassName?: string;
  cellClassName?: string;
  actions?: SchemaAction<Row>[];
}

export interface SchemaCatalogMetaField<Item> {
  key: string;
  label: string;
  value: (item: Item) => SchemaScalarValue;
}

export interface SchemaCatalogBadge<Item> {
  label: (item: Item) => SchemaScalarValue;
  tone?: (item: Item) => string | null | undefined;
  mode?: SchemaCatalogBadgeMode;
}

export interface SchemaCatalogCardSchema<Item> {
  title: (item: Item) => string;
  tag?: (item: Item) => SchemaScalarValue;
  badge?: SchemaCatalogBadge<Item>;
  description?: (item: Item) => SchemaScalarValue;
  metaFields: SchemaCatalogMetaField<Item>[];
  secondaryMetaFields?: SchemaCatalogMetaField<Item>[];
  actions?: SchemaAction<Item>[];
}
