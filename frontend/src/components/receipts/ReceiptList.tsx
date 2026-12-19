
import { Plus, ReceiptText, Trash2 } from "lucide-react";
import { useState } from "react";
import type { Receipt } from "@/lib/api";

interface Props {
  receipts: Receipt[];
  selectedId: number | null;
  onSelect: (receipt: Receipt) => void;
  onCreate: (title: string) => Promise<void>;
  onDelete: (id: number) => void;
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export function ReceiptList({
  receipts,
  selectedId,
  onSelect,
  onCreate,
  onDelete,
}: Props) {
  const [title, setTitle] = useState("");
  const [showForm, setShowForm] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!title.trim()) return;

    await onCreate(title.trim());
    setTitle("");
    setShowForm(false);
  }

  return (
    <aside>
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-sm font-medium">История расчётов</h2>
        <span className="text-xs text-muted-foreground">
          {receipts.length} чеков
        </span>
      </div>

      <button
        onClick={() => setShowForm(!showForm)}
        className="mb-3 flex h-9 w-full items-center justify-center gap-2 rounded-md bg-primary text-sm text-primary-foreground"
      >
        <Plus size={16} />
        Создать чек
      </button>

      {showForm && (
        <form onSubmit={handleSubmit} className="mb-4 space-y-3 rounded-md border border-border bg-card p-4">
          <input
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Название чека"
            maxLength={150}
            required
            className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
          />
          <div className="flex gap-2">
            <button className="h-9 rounded-md bg-primary px-4 text-sm text-primary-foreground">
              Создать
            </button>
            <button
              type="button"
              onClick={() => setShowForm(false)}
              className="h-9 rounded-md border border-border px-4 text-sm"
            >
              Отмена
            </button>
          </div>
        </form>
      )}

      <div className="space-y-2">
        {receipts.map((receipt) => (
          <div
            key={receipt.id}
            className={`group flex items-center gap-2 rounded-md border p-3 ${
              selectedId === receipt.id
                ? "border-primary bg-secondary"
                : "border-border bg-card hover:bg-secondary/50"
            }`}
          >
            <button
              onClick={() => onSelect(receipt)}
              className="min-w-0 flex-1 text-left"
            >
              <div className="truncate text-sm font-medium">
                {receipt.title}
              </div>
              <div className="mt-1 text-xs text-muted-foreground">
                {formatDate(receipt.created_at)}
              </div>
            </button>

            <button
              onClick={() => onDelete(receipt.id)}
              title="Удалить чек"
              className="rounded p-2 text-muted-foreground hover:bg-red-50 hover:text-red-600"
            >
              <Trash2 size={15} />
            </button>
          </div>
        ))}

        {receipts.length === 0 && (
          <div className="rounded-md border border-dashed border-border px-4 py-10 text-center">
            <ReceiptText size={24} className="mx-auto mb-3 text-muted-foreground" />
            <p className="text-sm font-medium">Пока нет чеков</p>
            <p className="mt-1 text-xs text-muted-foreground">
              Создайте первый чек
            </p>
          </div>
        )}
      </div>
    </aside>
  );
}
