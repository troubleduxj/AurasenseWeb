import type { Meta, StoryObj } from "@storybook/vue3";
import BaseButton from "../BaseButton.vue";

const meta: Meta<typeof BaseButton> = {
  title: "Common/BaseButton",
  component: BaseButton,
  tags: ["autodocs"],
  argTypes: {
    variant: {
      control: "select",
      options: ["primary", "secondary", "ghost", "danger"],
    },
    size: {
      control: "select",
      options: ["sm", "md", "lg"],
    },
    disabled: { control: "boolean" },
    loading: { control: "boolean" },
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

export const Primary: Story = {
  args: {
    variant: "primary",
    size: "md",
    disabled: false,
    loading: false,
    default: "Primary Button",
  },
};

export const Secondary: Story = {
  args: {
    variant: "secondary",
    size: "md",
    default: "Secondary Button",
  },
};

export const Danger: Story = {
  args: {
    variant: "danger",
    size: "md",
    default: "Danger Button",
  },
};

export const Disabled: Story = {
  args: {
    variant: "primary",
    disabled: true,
    default: "Disabled Button",
  },
};
