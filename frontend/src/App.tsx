
import { Button } from "@/components/ui/button";
import { Plus, ReceiptText } from "lucide-react";

function App() {
  return (
    <main className="min-h-screen bg-[#F7F7F5] text-[#252923]">
      <div className="mx-auto max-w-5xl px-6 py-7">

        <header className="flex items-center justify-between border-b border-[#E1E1DC] pb-5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-md bg-[#263C32] text-white">
              <ReceiptText size={19} />
            </div>

            <span className="text-lg font-semibold tracking-tight">
              Раздели чек
            </span>
          </div>

          <span className="text-sm text-[#777970]">
            Главная
          </span>
        </header>

        <section className="pt-12">
          <h1 className="text-3xl font-semibold tracking-tight">
            Ваши чеки
          </h1>

          <p className="mt-2 text-sm text-[#777970]">
            Создавайте чеки и распределяйте общие расходы.
          </p>
        </section>

        <section className="mt-10">
          <div className="flex items-center justify-between border-b border-[#E1E1DC] pb-4">
            <h2 className="text-base font-medium">
              История расчётов
            </h2>

            <Button className="h-9 rounded-md bg-[#263C32] px-4 text-sm hover:bg-[#354F42]">
              <Plus size={16} />
              Создать чек
            </Button>
          </div>

          <div className="flex min-h-[280px] flex-col items-center justify-center text-center">
            <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-md border border-[#E1E1DC] bg-white">
              <ReceiptText size={22} className="text-[#777970]" />
            </div>

            <h3 className="text-sm font-medium">
              Пока нет чеков
            </h3>

            <p className="mt-2 max-w-xs text-sm leading-6 text-[#777970]">
              Создайте первый чек, добавьте участников и распределите расходы.
            </p>
          </div>
        </section>

        <footer className="mt-16 border-t border-[#E1E1DC] pt-5">
          <p className="text-xs text-[#92938D]">
            Раздели чек · Учёт общих расходов
          </p>
        </footer>

      </div>
    </main>
  );
}

export default App;
