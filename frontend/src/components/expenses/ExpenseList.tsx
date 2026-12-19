
import { useState } from "react";
import { Plus } from "lucide-react";
import type { Expense, Participant } from "@/lib/api";

interface Props {
  expenses: Expense[];
  participants: Participant[];
  onAdd: (
    name: string,
    amount: number,
    payerId: number,
    shareIds: number[]
  ) => Promise<void>;
}

function formatMoney(kopecks: number) {
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
  }).format(kopecks / 100);
}

export function ExpenseList({
  expenses,
  participants,
  onAdd,
}: Props) {
  const [name, setName] = useState("");
  const [amount, setAmount] = useState("");
  const [payerId, setPayerId] = useState("");
  const [shareIds, setShareIds] = useState<number[]>([]);

  function toggleShare(id: number) {
    setShareIds((current) =>
      current.includes(id)
        ? current.filter((item) => item !== id)
        : [...current, id]
    );
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const value = Number(amount.replace(",", "."));

    if (!name.trim() || !Number.isFinite(value) || value <= 0) return;
    if (!payerId || shareIds.length === 0) return;

    await onAdd(name.trim(), Math.round(value * 100), Number(payerId), shareIds);

    setName("");
    setAmount("");
    setPayerId("");
    setShareIds([]);
  }

  return (
    <div className="rounded-md border border-border bg-card p-5">
      <h3 className="mb-4 font-medium">Покупки</h3>

      <div className="space-y-3">
        {expenses.map((expense) => {
          const payer = participants.find(
            (person) => person.id === expense.paid_by_participant_id
          );

          return (
            <div
              key={expense.id}
              className="flex items-center justify-between border-b border-border pb-3 last:border-0"
            >
              <div>
                <p className="text-sm font-medium">{expense.name}</p>
                <p className="mt-1 text-xs text-muted-foreground">
                  Оплатил: {payer?.name ?? "Неизвестно"}
                </p>
              </div>

              <span className="text-sm font-medium tabular-nums">
                {formatMoney(expense.amount_kopecks)}
              </span>
            </div>
          );
        })}

        {expenses.length === 0 && (
          <p className="py-4 text-center text-sm text-muted-foreground">
            Добавьте первую покупку.
          </p>
        )}
      </div>

      {participants.length > 0 && (
        <form onSubmit={handleSubmit} className="mt-5 space-y-4 border-t border-border pt-5">
          <h4 className="text-sm font-medium">Добавить покупку</h4>

          <div className="grid gap-3 sm:grid-cols-2">
            <input
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Название блюда"
              maxLength={150}
              required
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            />

            <input
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              placeholder="Стоимость, ₽"
              type="number"
              min="0.01"
              step="0.01"
              required
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm">Кто оплатил?</label>
            <select
              value={payerId}
              onChange={(event) => setPayerId(event.target.value)}
              required
              className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
            >
              <option value="">Выберите плательщика</option>
              {participants.map((person) => (
                <option key={person.id} value={person.id}>
                  {person.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm">
              Между кем разделить стоимость?
            </label>

            <div className="flex flex-wrap gap-2">
              {participants.map((person) => (
                <label
                  key={person.id}
                  className={`cursor-pointer rounded-md border px-3 py-2 text-sm ${
                    shareIds.includes(person.id)
                      ? "border-primary bg-secondary"
                      : "border-border hover:bg-secondary/50"
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={shareIds.includes(person.id)}
                    onChange={() => toggleShare(person.id)}
                    className="mr-2 accent-[#263C32]"
                  />
                  {person.name}
                </label>
              ))}
            </div>
          </div>

          <button className="inline-flex h-10 items-center gap-2 rounded-md bg-primary px-4 text-sm text-primary-foreground">
            <Plus size={16} />
            Добавить покупку
          </button>
        </form>
      )}
    </div>
  );
}
