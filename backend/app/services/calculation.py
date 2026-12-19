
def split_equally(total: int, participant_ids: list[int]) -> dict[int, int]:
    if total <= 0:
        raise ValueError("Сумма должна быть положительной")

    if not participant_ids:
        raise ValueError("Необходимо выбрать участников")

    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("Участники не должны повторяться")

    ordered_ids = sorted(participant_ids)
    base, remainder = divmod(total, len(ordered_ids))

    return {
        participant_id: base + (1 if index < remainder else 0)
        for index, participant_id in enumerate(ordered_ids)
    }


def calculate_transfers(balances: dict[int, int]) -> list[dict]:
    debtors = [
        {"id": participant_id, "amount": -balance}
        for participant_id, balance in sorted(balances.items())
        if balance < 0
    ]

    creditors = [
        {"id": participant_id, "amount": balance}
        for participant_id, balance in sorted(balances.items())
        if balance > 0
    ]

    transfers = []

    debtor_index = 0
    creditor_index = 0

    while debtor_index < len(debtors) and creditor_index < len(creditors):
        debtor = debtors[debtor_index]
        creditor = creditors[creditor_index]

        amount = min(debtor["amount"], creditor["amount"])

        transfers.append({
            "from_participant_id": debtor["id"],
            "to_participant_id": creditor["id"],
            "amount_kopecks": amount,
        })

        debtor["amount"] -= amount
        creditor["amount"] -= amount

        if debtor["amount"] == 0:
            debtor_index += 1

        if creditor["amount"] == 0:
            creditor_index += 1

    return transfers
