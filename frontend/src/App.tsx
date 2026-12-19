
import { useEffect, useState } from "react";
import { RefreshCw, ReceiptText, Users, Wallet } from "lucide-react";

import { Header } from "@/components/layout/Header";
import { ReceiptList } from "@/components/receipts/ReceiptList";
import { ParticipantList } from "@/components/participants/ParticipantList";
import { ExpenseList } from "@/components/expenses/ExpenseList";
import { CalculationResult } from "@/components/calculation/CalculationResult";

import {
  api,
  type Receipt,
  type Participant,
  type Expense,
  type Calculation,
} from "@/lib/api";

function formatMoney(kopecks: number) {
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
  }).format(kopecks / 100);
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function App() {
  const [receipts, setReceipts] = useState<Receipt[]>([]);
  const [selectedReceipt, setSelectedReceipt] = useState<Receipt | null>(null);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [calculation, setCalculation] = useState<Calculation | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function loadReceipts() {
    try {
      setReceipts(await api.getReceipts());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки чеков");
    }
  }

  async function loadReceiptDetails(receipt: Receipt) {
    setSelectedReceipt(receipt);
    setCalculation(null);
    setError("");

    try {
      const [people, items] = await Promise.all([
        api.getParticipants(receipt.id),
        api.getExpenses(receipt.id),
      ]);

      setParticipants(people);
      setExpenses(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось открыть чек");
    }
  }

  useEffect(() => {
    void loadReceipts();
  }, []);

  async function handleCreateReceipt(title: string) {
    setLoading(true);
    setError("");

    try {
      const receipt = await api.createReceipt(title);
      await loadReceipts();
      await loadReceiptDetails(receipt);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось создать чек");
    } finally {
      setLoading(false);
    }
  }

  async function handleAddParticipant(name: string) {
    if (!selectedReceipt) return;

    setLoading(true);
    setError("");

    try {
      const person = await api.addParticipant(selectedReceipt.id, name);
      setParticipants((current) => [...current, person]);
      setCalculation(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось добавить участника");
    } finally {
      setLoading(false);
    }
  }

  async function handleAddExpense(
    name: string,
    amount: number,
    payerId: number,
    shareIds: number[]
  ) {
    if (!selectedReceipt) return;

    setLoading(true);
    setError("");

    try {
      const expense = await api.addExpense(
        selectedReceipt.id,
        name,
        amount,
        payerId
      );

      await api.distributeExpense(
        selectedReceipt.id,
        expense.id,
        shareIds
      );

      setExpenses((current) => [...current, expense]);
      setCalculation(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось добавить покупку");
    } finally {
      setLoading(false);
    }
  }

  async function handleCalculate() {
    if (!selectedReceipt) return;

    setLoading(true);
    setError("");

    try {
      setCalculation(await api.calculate(selectedReceipt.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось рассчитать долги");
      setCalculation(null);
    } finally {
      setLoading(false);
    }
  }

  async function handleDeleteReceipt(id: number) {
    if (!window.confirm("Удалить этот чек и все связанные данные?")) return;

    setLoading(true);
    setError("");

    try {
      await api.deleteReceipt(id);

      if (selectedReceipt?.id === id) {
        setSelectedReceipt(null);
        setParticipants([]);
        setExpenses([]);
        setCalculation(null);
      }

      await loadReceipts();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось удалить чек");
    } finally {
      setLoading(false);
    }
  }

  const total = expenses.reduce(
    (sum, expense) => sum + expense.amount_kopecks,
    0
  );

  return (
    <main className="min-h-screen bg-background text-foreground">
      <div className="mx-auto max-w-6xl px-5 py-7 md:px-8">
        <Header />

        {error && (
          <div className="mt-5 flex items-center justify-between rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            {error}
            <button onClick={() => setError("")}>Закрыть</button>
          </div>
        )}

        <section className="py-10">
          <h1 className="text-3xl font-semibold tracking-tight">
            Ваши чеки
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Создавайте чеки и распределяйте расходы между участниками.
          </p>
        </section>

        <div className="grid gap-8 lg:grid-cols-[320px_1fr]">
          <ReceiptList
            receipts={receipts}
            selectedId={selectedReceipt?.id ?? null}
            onSelect={(receipt) => void loadReceiptDetails(receipt)}
            onCreate={handleCreateReceipt}
            onDelete={(id) => void handleDeleteReceipt(id)}
          />

          <section className="min-w-0">
            {!selectedReceipt ? (
              <div className="flex min-h-[350px] flex-col items-center justify-center rounded-md border border-dashed border-border bg-card/50 px-5 text-center">
                <ReceiptText size={30} className="mb-4 text-muted-foreground" />
                <h2 className="font-medium">Чек не выбран</h2>
                <p className="mt-2 max-w-sm text-sm text-muted-foreground">
                  Выберите чек из истории или создайте новый.
                </p>
              </div>
            ) : (
              <div className="space-y-6">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border pb-4">
                  <div>
                    <h2 className="text-xl font-semibold">
                      {selectedReceipt.title}
                    </h2>
                    <p className="mt-1 text-xs text-muted-foreground">
                      Создан {formatDate(selectedReceipt.created_at)}
                    </p>
                  </div>

                  <button
                    onClick={() => void handleCalculate()}
                    disabled={loading || expenses.length === 0}
                    className="inline-flex h-9 items-center gap-2 rounded-md bg-primary px-4 text-sm text-primary-foreground disabled:opacity-50"
                  >
                    <RefreshCw size={15} />
                    Рассчитать
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-3">
                  <div className="rounded-md border border-border bg-card p-4">
                    <Users size={18} className="mb-3 text-muted-foreground" />
                    <p className="text-xs text-muted-foreground">Участники</p>
                    <p className="mt-1 text-2xl font-semibold">
                      {participants.length}
                    </p>
                  </div>

                  <div className="rounded-md border border-border bg-card p-4">
                    <ReceiptText size={18} className="mb-3 text-muted-foreground" />
                    <p className="text-xs text-muted-foreground">Покупки</p>
                    <p className="mt-1 text-2xl font-semibold">
                      {expenses.length}
                    </p>
                  </div>

                  <div className="rounded-md border border-border bg-card p-4">
                    <Wallet size={18} className="mb-3 text-muted-foreground" />
                    <p className="text-xs text-muted-foreground">Общая сумма</p>
                    <p className="mt-1 text-xl font-semibold">
                      {formatMoney(total)}
                    </p>
                  </div>
                </div>

                <ParticipantList
                  participants={participants}
                  onAdd={handleAddParticipant}
                />

                <ExpenseList
                  expenses={expenses}
                  participants={participants}
                  onAdd={handleAddExpense}
                />

                {calculation && (
                  <CalculationResult calculation={calculation} />
                )}
              </div>
            )}
          </section>
        </div>

        {loading && (
          <p className="mt-4 text-right text-xs text-muted-foreground">
            Выполняется запрос...
          </p>
        )}
      </div>
    </main>
  );
}

export default App;
