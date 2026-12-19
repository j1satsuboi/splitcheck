
const API_URL = "http://localhost:8000/api";

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail ?? "Не удалось выполнить запрос"
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

export interface Receipt {
  id: number;
  title: string;
  status: string;
  created_at: string;
}

export interface Participant {
  id: number;
  receipt_id: number;
  name: string;
}

export interface Expense {
  id: number;
  receipt_id: number;
  name: string;
  amount_kopecks: number;
  paid_by_participant_id: number;
}

export interface ParticipantBalance {
  participant_id: number;
  name: string;
  paid_kopecks: number;
  share_kopecks: number;
  balance_kopecks: number;
}

export interface Transfer {
  from_participant_id: number;
  from_name: string;
  to_participant_id: number;
  to_name: string;
  amount_kopecks: number;
}

export interface Calculation {
  total_kopecks: number;
  balances: ParticipantBalance[];
  transfers: Transfer[];
}

export const api = {
  getReceipts: () =>
    request<Receipt[]>("/receipts"),

  createReceipt: (title: string) =>
    request<Receipt>("/receipts", {
      method: "POST",
      body: JSON.stringify({ title }),
    }),

  deleteReceipt: (id: number) =>
    request<void>(`/receipts/${id}`, {
      method: "DELETE",
    }),

  getParticipants: (receiptId: number) =>
    request<Participant[]>(`/receipts/${receiptId}/participants`),

  addParticipant: (receiptId: number, name: string) =>
    request<Participant>(`/receipts/${receiptId}/participants`, {
      method: "POST",
      body: JSON.stringify({ name }),
    }),

  getExpenses: (receiptId: number) =>
    request<Expense[]>(`/receipts/${receiptId}/expenses`),

  addExpense: (
    receiptId: number,
    name: string,
    amount_kopecks: number,
    paid_by_participant_id: number
  ) =>
    request<Expense>(`/receipts/${receiptId}/expenses`, {
      method: "POST",
      body: JSON.stringify({
        name,
        amount_kopecks,
        paid_by_participant_id,
      }),
    }),

  distributeExpense: (
    receiptId: number,
    expenseId: number,
    participantIds: number[]
  ) =>
    request(`/receipts/${receiptId}/expenses/${expenseId}/shares`, {
      method: "PUT",
      body: JSON.stringify({
        mode: "equal",
        participant_ids: participantIds,
      }),
    }),

  calculate: (receiptId: number) =>
    request<Calculation>(`/receipts/${receiptId}/calculate`),
};
