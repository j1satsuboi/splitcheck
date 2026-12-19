
import { ArrowRight } from "lucide-react";
import type { Calculation } from "@/lib/api";

interface Props {
  calculation: Calculation;
}

function formatMoney(kopecks: number) {
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
  }).format(kopecks / 100);
}

export function CalculationResult({ calculation }: Props) {
  return (
    <div className="rounded-md border border-border bg-card p-5">
      <div className="flex items-center justify-between gap-3">
        <h3 className="font-semibold">Результат расчёта</h3>
        <span className="text-lg font-semibold tabular-nums">
          {formatMoney(calculation.total_kopecks)}
        </span>
      </div>

      <div className="mt-5">
        <h4 className="mb-3 text-sm font-medium">Баланс участников</h4>

        <div className="space-y-3">
          {calculation.balances.map((balance) => (
            <div
              key={balance.participant_id}
              className="flex items-center justify-between gap-3 text-sm"
            >
              <span>{balance.name}</span>
              <span
                className={`font-medium tabular-nums ${
                  balance.balance_kopecks > 0
                    ? "text-emerald-700"
                    : balance.balance_kopecks < 0
                      ? "text-red-700"
                      : "text-muted-foreground"
                }`}
              >
                {balance.balance_kopecks > 0 ? "+" : ""}
                {formatMoney(balance.balance_kopecks)}
              </span>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-6 border-t border-border pt-5">
        <h4 className="mb-3 text-sm font-medium">
          Кому перевести деньги
        </h4>

        {calculation.transfers.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            Все расчёты завершены. Никто никому не должен.
          </p>
        ) : (
          <div className="space-y-3">
            {calculation.transfers.map((transfer, index) => (
              <div
                key={index}
                className="flex flex-wrap items-center justify-between gap-3 rounded-md bg-secondary/60 p-3"
              >
                <div className="flex items-center gap-2 text-sm">
                  <span className="font-medium">{transfer.from_name}</span>
                  <ArrowRight size={15} className="text-muted-foreground" />
                  <span className="font-medium">{transfer.to_name}</span>
                </div>

                <span className="font-semibold tabular-nums">
                  {formatMoney(transfer.amount_kopecks)}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
