
import { useState } from "react";
import { Plus } from "lucide-react";
import type { Participant } from "@/lib/api";

interface Props {
  participants: Participant[];
  onAdd: (name: string) => Promise<void>;
}

export function ParticipantList({ participants, onAdd }: Props) {
  const [name, setName] = useState("");

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!name.trim()) return;

    await onAdd(name.trim());
    setName("");
  }

  return (
    <div className="rounded-md border border-border bg-card p-5">
      <h3 className="mb-4 font-medium">Участники</h3>

      <div className="mb-4 flex flex-wrap gap-2">
        {participants.map((person) => (
          <span
            key={person.id}
            className="rounded-md border border-border bg-secondary px-3 py-1.5 text-sm"
          >
            {person.name}
          </span>
        ))}

        {participants.length === 0 && (
          <p className="text-sm text-muted-foreground">
            Участников пока нет.
          </p>
        )}
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-2 sm:flex-row">
        <input
          value={name}
          onChange={(event) => setName(event.target.value)}
          placeholder="Имя участника"
          maxLength={100}
          required
          className="h-10 flex-1 rounded-md border border-input bg-background px-3 text-sm"
        />

        <button className="inline-flex h-10 items-center justify-center gap-2 rounded-md border border-border px-4 text-sm hover:bg-secondary">
          <Plus size={15} />
          Добавить
        </button>
      </form>
    </div>
  );
}
