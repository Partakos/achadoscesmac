import { Text, TextInput, type TextInputProps, View } from "react-native";

type TextFieldProps = TextInputProps & {
  label: string;
  error?: string;
};

export function TextField({ label, error, multiline, ...props }: TextFieldProps) {
  return (
    <View>
      <Text className="mb-2 text-sm font-medium text-foreground">{label}</Text>
      <TextInput
        {...props}
        multiline={multiline}
        placeholderTextColor="#9CA3AF"
        textAlignVertical={multiline ? "top" : "center"}
        className={multiline ? "min-h-[120px] rounded-2xl border border-border bg-background px-4 py-4 text-base text-foreground" : "rounded-2xl border border-border bg-background px-4 py-4 text-base text-foreground"}
      />
      {error ? <Text className="mt-2 text-sm text-error">{error}</Text> : null}
    </View>
  );
}

