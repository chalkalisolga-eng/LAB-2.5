from datetime import datetime
from enum import Enum
from dataclasses import dataclass
from typing import List

# --- Базові сутності ---
class PrecipitationType(Enum):
    RAIN = "Дощ 🌧️"
    SNOW = "Сніг ❄️"
    CLEAR = "Ясно ☀️"

@dataclass
class WeatherRecord:
    date: datetime
    temperature: float
    precipitation: PrecipitationType

    def __repr__(self):
        return f"WeatherRecord('{self.date.strftime('%d.%m.%Y')}', {self.temperature}°C, {self.precipitation.name})"

# ==========================================
# 1. ФУНКТОР (Бізнес-логіка зі станом)
# ==========================================
class WeatherAnomalyDetector:
    """
    Функтор, що виявляє погодні аномалії (шторм, заморозки)
    і запам'ятовує загальну кількість перевірок та знайдених аномалій.
    """
    def __init__(self, temp_threshold_high: float = 35.0, temp_threshold_low: float = -10.0):
        self.temp_threshold_high = temp_threshold_high
        self.temp_threshold_low = temp_threshold_low
        self.analyzed_count = 0
        self.anomalies_found = 0

    def __call__(self, record: WeatherRecord) -> bool:
        self.analyzed_count += 1
        
        # Логіка аномалії: занадто спекотно, занадто холодно, або сніг влітку (червень-серпень)
        is_extreme_temp = record.temperature >= self.temp_threshold_high or record.temperature <= self.temp_threshold_low
        is_summer_snow = record.precipitation == PrecipitationType.SNOW and record.date.month in [6, 7, 8]
        
        if is_extreme_temp or is_summer_snow:
            self.anomalies_found += 1
            return True
        return False

# ==========================================
# 2. ВЛАСНИЙ ІТЕРАТОР (Фільтрація)
# ==========================================
class PrecipitationIterator:
    """
    Окремий клас-ітератор, який повертає лише ті дні,
    коли був певний тип опадів (наприклад, тільки Дощ).
    """
    def __init__(self, records: List[WeatherRecord], target_precipitation: PrecipitationType):
        # Фільтруємо потрібні записи
        self._filtered_records = [r for r in records if r.precipitation == target_precipitation]
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index < len(self._filtered_records):
            record = self._filtered_records[self.index]
            self.index += 1
            return record
        raise StopIteration

# ==========================================
# 3. КЛАС-МЕНЕДЖЕР ТА ГЕНЕРАТОР (yield)
# ==========================================
class MeteoStation:
    def __init__(self, name: str):
        self.name = name
        self._records: List[WeatherRecord] = []
        # Композиція: станція має власний детектор аномалій (Функтор)
        self.anomaly_detector = WeatherAnomalyDetector(temp_threshold_high=35.0, temp_threshold_low=-15.0)

    def add_record(self, record: WeatherRecord):
        self._records.append(record)

    # --- Генератор (Пагінація) ---
    def generate_records_by_pages(self, page_size: int):
        """Лінива видача записів порціями (сторінками) для економії пам'яті"""
        print(f"\n--- Генерація сторінками (по {page_size} записи) ---")
        for i in range(0, len(self._records), page_size):
            yield self._records[i : i + page_size]

    # --- Метод для виклику власного ітератора ---
    def get_precipitation_iterator(self, target: PrecipitationType):
        return PrecipitationIterator(self._records, target)


# ==========================================
# БЛОК ДЕМОНСТРАЦІЇ (Для скріншотів)
# ==========================================
if __name__ == "__main__":
    print("=== Демонстрація Лабораторної №5 (Метеоаналізатор) ===\n")
    
    station = MeteoStation("Вінниця-Центр")
    
    # Додаємо тестові записи (нормальні та аномальні)
    station.add_record(WeatherRecord(datetime(2026, 1, 10), -5.0, PrecipitationType.SNOW))
    station.add_record(WeatherRecord(datetime(2026, 1, 15), -20.0, PrecipitationType.SNOW))  # Аномалія (сильний мороз)
    station.add_record(WeatherRecord(datetime(2026, 5, 20), 22.0, PrecipitationType.CLEAR))
    station.add_record(WeatherRecord(datetime(2026, 7, 10), 36.5, PrecipitationType.CLEAR))  # Аномалія (спека)
    station.add_record(WeatherRecord(datetime(2026, 7, 15), 18.0, PrecipitationType.SNOW))   # Аномалія (сніг влітку)
    station.add_record(WeatherRecord(datetime(2026, 10, 5), 12.0, PrecipitationType.RAIN))
    station.add_record(WeatherRecord(datetime(2026, 10, 6), 10.0, PrecipitationType.RAIN))

    # 1. Демонстрація Функтора
    print("--- Демонстрація Функтора (Виявлення аномалій) ---")
    for record in station._records:
        is_anomaly = station.anomaly_detector(record)
        if is_anomaly:
            print(f"⚠️ Увага! Аномалію знайдено: {record}")
            
    print(f"\n[СТАН ФУНКТОРА]: Проаналізовано записів: {station.anomaly_detector.analyzed_count}")
    print(f"[СТАН ФУНКТОРА]: Знайдено аномалій: {station.anomaly_detector.anomalies_found}")

    # 2. Демонстрація Кастомного Ітератора
    print("\n--- Демонстрація Ітератора (Фільтрація: тільки ДОЩ 🌧️) ---")
    rainy_days_iterator = station.get_precipitation_iterator(PrecipitationType.RAIN)
    for record in rainy_days_iterator:
        print(record)

    # 3. Демонстрація Генератора (Пагінація)
    # Видаємо по 3 записи за раз
    for page_num, page in enumerate(station.generate_records_by_pages(3), 1):
        print(f"Сторінка {page_num}:")
        for rec in page:
            print(f"  - {rec}")