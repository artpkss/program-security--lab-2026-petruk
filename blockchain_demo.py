#!/usr/bin/env python3
from datetime import datetime, timezone
import hashlib
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class Block:
    def __init__(self, index: int, data: str, previous_hash: str):
        self.index = index
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        payload = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self._create_genesis_block()]

    def _create_genesis_block(self) -> Block:
        return Block(0, "Genesis Block: Ініціалізація реєстру", "0" * 64)

    def add_block(self, data: str):
        prev_block = self.chain[-1]
        new_block = Block(len(self.chain), data, prev_block.hash)
        self.chain.append(new_block)

    def is_chain_valid(self) -> tuple[bool, str]:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.calculate_hash():
                return False, f"Порушення у блоці #{current.index}: поточний хеш не відповідає вмісту!"
            if current.previous_hash != previous.hash:
                return False, f"Порушення зв'язку між блоком #{previous.index} та блоком #{current.index}!"
        return True, "Ланцюг повністю цілісний."

    def repair_chain_from(self, start_index: int):
        """Повторне формування зміненого та всіх наступних блоків."""
        for i in range(start_index, len(self.chain)):
            if i > 0:
                self.chain[i].previous_hash = self.chain[i - 1].hash
            self.chain[i].hash = self.chain[i].calculate_hash()


def main():
    bc = Blockchain()
    events = [
        "Користувач rose-01 отримав доступ до ресурсу /api/books",
        "Створено запис про видачу книги ID=101 користувачу rose-01",
        "Користувач tulip-02 оновив метадані профілю",
        "Зафіксовано повернення книги ID=101 користувачем rose-01",
        "Архівація журналу аудиту за зміну #1"
    ]
    for ev in events:
        bc.add_block(ev)

    print("=== 1. ПОЧАТКОВИЙ СТАН БЛОКЧЕЙНУ (6 блоків) ===")
    for b in bc.chain:
        print(f"Блок #{b.index} | prev: {b.previous_hash[:12]}... | hash: {b.hash[:12]}... | дані: {b.data}")
    print("Перевірка цілісності:", bc.is_chain_valid(), "\n")

    print("=== 2. НЕСАНКЦІОНОВАНА ЗМІНА ДАНИХ У БЛОЦІ #2 ===")
    bc.chain[2].data = "ПІДМІНА: Книга ID=101 списана без повернення"
    print("Перевірка після зміни даних:", bc.is_chain_valid(), "\n")

    print("=== 3. ВІДНОВЛЕННЯ КОРЕКТНОСТІ ЛАНЦЮГА (ПЕРЕРАХУНОК З БЛОКУ #2) ===")
    bc.repair_chain_from(2)
    for b in bc.chain:
        print(f"Блок #{b.index} | prev: {b.previous_hash[:12]}... | hash: {b.hash[:12]}... | дані: {b.data}")
    print("Перевірка після відновлення:", bc.is_chain_valid())


if __name__ == "__main__":
    main()