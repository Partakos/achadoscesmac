import { Text, TouchableOpacity } from "react-native";

type PrimaryButtonProps = {
  title: string;
  onPress: () => void;
  variant?: "primary" | "secondary";
};

export function PrimaryButton({ title, onPress, variant = "primary" }: PrimaryButtonProps) {
  const buttonClassName =
    variant === "primary"
      ? "items-center rounded-2xl bg-primary px-5 py-4"
      : "items-center rounded-2xl border border-border bg-surface px-5 py-4";

  const textClassName = variant === "primary" ? "text-base font-semibold text-white" : "text-base font-semibold text-foreground";

  return (
    <TouchableOpacity onPress={onPress} className={buttonClassName} activeOpacity={0.85}>
      <Text className={textClassName}>{title}</Text>
    </TouchableOpacity>
  );
}

