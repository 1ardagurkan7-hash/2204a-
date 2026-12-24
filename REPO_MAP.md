# REPO_MAP

Otomatik üretilir: `python3 scripts/update_map.py` (elle düzenleme; zaman damgası içermez).

## src/ — 15 Python dosyası

- `src/otel/__init__.py` — Bağımsız odalardan oluşan müdahalesiz otel simülasyonu.
  - Sınıf veya fonksiyon tanımı yok.
- `src/otel/__main__.py` — 25 odalı normal otelin geliştirme deneylerini çalıştır.
  - `def main()`
- `src/otel/config.py` — 25 odalı normal koşunun parametreleri. Kaynak docs/parametreler.md.
  - `class HotelConfig`
    - `def __post_init__(self)`
    - `def base_load_kw(self)`
    - `def occupied_count(self)`
    - `def permitted_count(self)`
- `src/otel/power.py` — Klima dışı yük, otel sayaçları ve sabit güç pencereleri.
  - `def hotel_power(time_s: np.ndarray, outdoor_c: np.ndarray, readings: pd.DataFrame, cfg: HotelConfig)`
  - `def other_load_kw(cfg: HotelConfig, samples: int)`
- `src/otel/report.py` — Tohumlu deney kayıtlarını dışa aktar ve örnek koşuları çiz.
  - `def _label(result: HotelResult)`
  - `def _plot(result: HotelResult, room_energy: pd.Series, path: Path, limits: tuple[float, float])`
  - `def _room_table(result: HotelResult)`
  - `def _summary(result: HotelResult)`
  - `def write_report(output: Path, *, all_traces: bool = False)`
- `src/otel/rooms.py` — Oda, misafir ve çalışma durumları.
  - `class Guest`
  - `class Room`
    - `def initial_c(self)`
  - `class RoomState`
  - `def generate_rooms(cfg: HotelConfig)`
- `src/otel/simulation.py` — Ortak saatte 24 saat dengeleme ve normal ölçüm.
  - `class HotelResult`
  - `def _day(rooms, initial, times, outdoor, solar, *, record: bool)`
  - `def _step(room: Room, state: RoomState, t: int, air: float, sun: float)`
  - `def simulate(cfg: HotelConfig)`
- `src/tek_oda/__init__.py` — Arayüzden bağımsız tek oda deneyi.
  - Sınıf veya fonksiyon tanımı yok.
- `src/tek_oda/__main__.py` — İki hava profilinin deney kaydını, hata tablosunu ve grafiklerini yaz.
  - `def _differences(frame: pd.DataFrame, fine: pd.DataFrame, cfg: Config)`
  - `def _plot(frames: dict[str, pd.DataFrame], profile: str, path: Path, guarded: pd.DataFrame | None = None)`
  - `def _plot_sensitivity(df: pd.DataFrame, path: Path)`
  - `def report(output: Path)`
- `src/tek_oda/config.py` — docs/parametreler.md içindeki temel deney ve cihaz değerleri.
  - `class Config`
    - `def __post_init__(self)`
- `src/tek_oda/controller.py` — Örneklemeli termostat ve PI ile sürekli birinci dereceden kapasite tepkisi.
  - `class AC`
  - `def advance(ac: AC, cfg: Config)`
  - `def control(ac: AC, error: float, cfg: Config)`
- `src/tek_oda/experiment.py` — Günlük dengeleme ve eşleştirilmiş deneyler.
  - `def _day(cfg: Config, temp: float, ac: AC, duration_s: int, *, record: bool = True, guard_c: float | None = None)`
  - `def room_step(cfg: Config, time_s: int, temp_c: float, ac: AC, setpoint_c: float, outdoor_c: float, solar_kw: float)`
  - `def run(cfg: Config, *, initial: tuple[float, AC] | None = None)`
  - `def run_guarded(cfg: Config, *, duration_s: int = DURATIONS['tf'], margin_c: float = 0.3, comfort_limit_c: float | None = None, initial: tuple[float, AC] | None = None)`
  - `def warm_up(cfg: Config)`
- `src/tek_oda/metrics.py` — Adım ortalamalarından enerji, ısı dengesi ve komut etkisi.
  - `def _effective_stop(case: pd.DataFrame, duration_s: int, cfg: Config)`
  - `def _warming(event: pd.DataFrame, cfg: Config)`
  - `def balance_error(frame: pd.DataFrame, cfg: Config)`
  - `def compare(normal: pd.DataFrame, case: pd.DataFrame, duration_s: int, cfg: Config, *, comfort_limit_c: float | None = None)`
  - `def compressor_regimes(normal: pd.DataFrame, case: pd.DataFrame, duration_s: int, cfg: Config, *, tol_kw: float = 1e-09)`
  - `def energy(power_kw, dt_s: int)`
- `src/tek_oda/physics.py` — Tek düğümlü oda ve günlük dış koşullar.
  - `def analytic_temperature(time_h: np.ndarray | float, t0: float, outdoor: float, solar: float, q: float, cfg: Config)`
  - `def next_temperature(temp: float, outdoor: float, solar: float, q: float, cfg: Config)`
  - `def weather(hour: np.ndarray, cfg: Config)`
- `src/tek_oda/sensitivity.py` — Tek yönlü parametre duyarlılığı ve sabit koşullarda analitik doğrulama.
  - `def analytic_validation(base_cfg: Config | None = None, *, outdoor_c: float = 35.0, solar_kw: float = 0.4, hours: float = 4.0)`
  - `def run_sensitivity(base_cfg: Config | None = None, *, grid: dict[str, tuple[float, ...]] | None = None, cases: tuple[str, ...] = ('I', 'tf'))`

## tests/ — 7 test dosyası, 52 test fonksiyonu

- `tests/test_config.py` — 4 test fonksiyonu
- `tests/test_controller.py` — 8 test fonksiyonu
- `tests/test_experiment.py` — 10 test fonksiyonu
- `tests/test_hotel.py` — 12 test fonksiyonu
- `tests/test_metrics.py` — 6 test fonksiyonu
- `tests/test_physics.py` — 4 test fonksiyonu
- `tests/test_validation_and_sensitivity.py` — 8 test fonksiyonu

## docs/ — 16 Markdown belgesi

- `docs/01-proje-kapsami.md` — # Kapsam · ## Sentetik otel
- `docs/02-literatur-ve-ozgunluk.md` — # Literatür, araştırma soruları ve özgünlük · ## Literatür özeti · ## Araştırma soruları · ## Sınanabilir hipotezler · ## Özgünlük sınırı
- `docs/03-fiziksel-simulasyon-modeli.md` — # Oda ve inverter modeli · ## Tek odada uygulama sırası
- `docs/04-klima-kontrol-mekanizmasi.md` — # Kontrol ve karşılaştırma kolları
- `docs/05-konfor-ve-adalet-algoritmasi.md` — # Konfor ve adalet
- `docs/06-kontrollu-geri-donus.md` — # Geri dönüş ve ikincil pik · ## Otel deneyinin bitiş düzenleri · ## Trafo sonrasındaki alt deney
- `docs/07-veri-ve-model-dogrulama.md` — # İlk fizik deneyi ve doğrulama düzeyleri · ## Doğrulama düzeylerinin ayrımı · ## Tek oda ölçüm yöntemi · ## Aşama 2A normal otel kontrolleri
- `docs/08-deney-tasarimi-ve-metrikler.md` — # Deney tasarımı · ## Hedef ve ölçüm · ## İstatistik
- `docs/09-gelistirme-yol-haritasi.md` — # Yol haritası
- `docs/10-juri-paneli.md` — # Sonraki çalışmalar
- `docs/11-riskler-ve-sinirliliklar.md` — # Sınırlılıklar
- `docs/12-kaynakca.md` — # Kaynakça ve kullanım sınırları · ## Otel talep yanıtı, adalet ve ikincil pik · ## Oda 1R1C fiziği, iç ısı kazancı ve inverter klima parametreleri · ## Hava verisi · ## Trafo ve talep yanıtı
- `docs/13-trafo-ve-sebeke-modeli.md` — # İkinci aşama · sanal trafo · ## Ulaşılabilir hedef ve stres senaryosu ayrımı
- `docs/kucuk-otel/README.md` — # Aşama 2A · 25 odalı normal otel · ## Sonuçlar · ## Tohum 1 · dakika kayıtları · ## Grafikler
- `docs/parametreler.md` — # Sayısal parametreler · ## Oda ve inverter · ## Fizik deneyi ve geçiş · ## Tek oda başlangıcı ve ölçüm kararları · ## Otel ve kontrol · ## Aşama 2A normal küçük otel · ## Deney ve değerlendirme · ## Sanal trafo ve örnek denetimi
- `docs/tek-oda/README.md` — # İlk tek oda deneyinin sonuçları · ## Ana deney · Enerji, ikincil pik ve konfor · ## Konfor korumalı senaryo (60 dk pencere, erken sonlandırma) · ## Analitik doğrulama ve sayısal geçiş · ## Duyarlılık analizi · ## Zaman serisi grafikleri
