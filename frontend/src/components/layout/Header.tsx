
import { ReceiptText } from "lucide-react";

export function Header() {
  return (
    <header className="flex items-center justify-between border-b border-border pb-5">
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-md bg-primary text-primary-foreground">
          <ReceiptText size={19} />
        </div>
        <span className="text-lg font-semibold tracking-tight">
          Раздели чек
        </span>
      </div>
      <span className="text-sm text-muted-foreground">
        Учёт общих расходов
      </span>
    </header>
  );
}
