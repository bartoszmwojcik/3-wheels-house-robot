\newpage

# 7. Eksploatacja i utrzymanie

## 7.1 Akumulator LiPo

- **Ładowanie:** w torbie, na niepalnej podkładce, pod nadzorem, prądem do 1C (2,8 A; w ISDT z wbudowanym zasilaczem około 2 A). Zawsze z balansowaniem.
- **Rozładowanie:** nigdy poniżej 3,3 V na ogniwo pod obciążeniem. Alarm ustawiony na około 3,5 V. ESP32 zatrzymuje robota przy 3,4 V na ogniwo (20,4 V całego pakietu).
- **Przechowywanie:** jeśli robot nie jedzie dłużej niż kilka dni, ustaw pakiet w tryb Storage ładowarki (około 3,8 V na ogniwo) i trzymaj w torbie, w chłodnym miejscu.
- **Kontrola:** po każdej serii jazd obejrzyj pakiet. Spuchnięty, wgnieciony lub gorący pakiet wycofujesz z użytku.
- **Dziennik:** zapisuj liczbę cykli, napięcia po rozładowaniu i uwagi. Spadek pojemności lub nierównomierne ogniwa to sygnał do wymiany.
- **Czas pracy:** pakiet 22,2 V × 2,8 Ah to około 62 Wh. Przy poborze rzędu 20–35 W (Pi, czujniki, silniki) to typowo 1,5–2 godziny, ale zmierz własny wynik.

## 7.2 Upgrade bezpiecznika

Bezpiecznik szklany 5×20 mm w oprawie jest akceptowalny na początek, ale nie jest przeznaczony do bezpiecznego przerywania zwarcia z LiPo. Docelowo zamień go na **bezpiecznik samochodowy ATC/ATO 10–15 A** (nominalnie 32 V DC) w oprawie. Bezpiecznik umieść jak najbliżej akumulatora.

## 7.3 Kopie zapasowe

- **Karta microSD:** gdy system i ROS2 działają stabilnie, zrób pełny obraz karty (`dd` na komputerze lub narzędzie do obrazów) i trzymaj na innym dysku. Powtarzaj po większych zmianach.
- **Kod:** trzymaj w Git (firmware, pakiety ROS2, skrypty).
- **Dane i modele:** kopie na dysku zewnętrznym lub w sieci domowej. Dane treningowe to najcenniejszy zasób, bo ich zbieranie zajmuje godziny.
- **Konfiguracja:** pliki YAML, URDF, mapy.

## 7.4 Typowe usterki

| Objaw | Możliwa przyczyna | Co sprawdzić |
|---|---|---|
| Pi się nie uruchamia z przetwornicy | Zbyt niskie napięcie, zła polaryzacja | Napięcie 5,0 V na GPIO, kable |
| Pi restartuje się przy starcie silników | Spadek napięcia na szynie | Przekroje przewodów, kondensatory, ESP32 i Pi z oddzielnych odnóg |
| ESP32 resetuje się przy ruchu silników | Zakłócenia lub spadek zasilania | Kondensatory przy sterownikach, oddalenie przewodów |
| ToF nie wykrywa się na I2C | Zły XSHUT, brak przylutowanych pinów | Kolejność inicjalizacji, skan I2C |
| IMU zawiesza odczyt | Rozciąganie zegara I2C | Zmniejsz zegar I2C, tryb UART-RVC |
| Silnik kręci się w złą stronę | Zamienione przewody lub brak korekty | Zmiana znaku w firmware |
| Enkoder zlicza w odwrotną stronę | Zamienione kanały A i B | Zamiana A i B lub znaku |
| Robot ucieka w bok | Różne promienie kół, luz kółka | Kalibracja 4.6 |
| Odometria się rozjeżdża | Zła skala, poślizg kół | Kalibracja, powierzchnia |
| Lidar bez danych | Zły port, zła prędkość transmisji | `ls /dev/ttyUSB*`, ustawienia sterownika |
| micro-ROS się rozłącza | Kabel USB, brak synchronizacji | Kabel, restart agenta, reguła udev |
| Pi się grzeje, throttling | Słabe chłodzenie, obudowa | Radiator, przepływ powietrza |
| Opóźnienia przez Wi-Fi | Zasięg, DDS | Cyclone DDS, Wi-Fi 5 GHz, mniej tematów w sieci |
| Brak zasilania USB na urządzeniach | Prąd USB ograniczony przy zasilaniu GPIO | `PSU_MAX_CURRENT` lub `usb_max_current_enable` (2.3) |

## 7.5 Dalszy rozwój

- **Kamera** (np. kamera Raspberry Pi) i sieć obrazowa: największy skok możliwości, ale potrzebuje dużo więcej danych i prawdopodobnie GPU do treningu.
- **Dodatkowe czujniki:** tylny ToF, czujniki krawędzi podłogi.
- **Upgrade napędu:** szybszy silnik, jeśli 0,32 m/s jest za wolno.
- **Mikrofon i rozpoznawanie głosu** do wydawania instrukcji.
- **Stacja dokująca** do ładowania.

\newpage

# Dodatek A. Połączenia i tabela pinów

## A.1 Przydział pinów ESP32-S3-DevKitC-1 (N8R8)

Piny **nie używane** z powodu ograniczeń: 0, 3, 45, 46 (rozruchowe), 19–20 (USB), 26–37 (flash i PSRAM w N8R8), 48 (dioda RGB w niektórych wersjach). Poniższe przypisanie to propozycja. **Zweryfikuj w dokumentacji swojej płytki** przed lutowaniem.

| Funkcja | GPIO | Uwagi |
|---|---|---|
| I2C SDA | 8 | ToF, IMU |
| I2C SCL | 9 | ToF, IMU |
| ToF 1 XSHUT | 4 | Przód lewy |
| ToF 2 XSHUT | 5 | Przód prawy |
| ToF 3 XSHUT | 6 | Przód-skos lewy |
| ToF 4 XSHUT | 7 | Przód-skos prawy |
| Silnik L PWM | 10 | Sterownik L |
| Silnik L DIR | 11 | Sterownik L |
| Silnik P PWM | 12 | Sterownik P |
| Silnik P DIR | 13 | Sterownik P |
| FLT (oba sterowniki) | 14 | Wspólna linia, otwarty kolektor, podciągnięcie |
| Napięcie akumulatora (ADC) | 15 | Dzielnik 100 kΩ / 12 kΩ |
| SLP (oba sterowniki) | 16 | Wspólny pin; niski = wyłączone |
| Enkoder L, kanał A | 17 | Przez dzielnik |
| Enkoder L, kanał B | 18 | Przez dzielnik |
| Enkoder P, kanał A | 21 | Przez dzielnik |
| Enkoder P, kanał B | 38 | Przez dzielnik |
| Zderzak 1 (przód L) | 39 | Do masy, podciąganie wewn. |
| Zderzak 2 (przód P) | 40 | Do masy, podciąganie wewn. |
| Zderzak 3 (tył L) | 41 | Do masy, podciąganie wewn. |
| Zderzak 4 (tył P) | 42 | Do masy, podciąganie wewn. |
| IMU INT | 47 | Opcjonalnie |
| CS sterownika L (ADC) | 1 | Pomiar prądu, opcjonalnie |
| CS sterownika P (ADC) | 2 | Pomiar prądu, opcjonalnie |

Adresy I2C: ToF 0x30–0x33 (po zmianie), BNO085 0x4A, ewentualnie ToF w trakcie inicjalizacji 0x29.

## A.2 Dzielniki napięcia

**Sygnały enkoderów (5 V → 3,3 V).** Dla każdego z 4 kanałów: rezystor 1,8 kΩ od sygnału do punktu środkowego i rezystor 3,3 kΩ od punktu środkowego do masy; punkt środkowy do GPIO. Wyjście: około 3,2 V.

**Pomiar napięcia akumulatora.** 100 kΩ od plusa po wyłączniku do punktu środkowego, 12 kΩ do masy, 100 nF od punktu środkowego do masy; punkt środkowy do GPIO 15. Przy 25,2 V napięcie na pinie to około 2,7 V (w zakresie ADC). Skalibruj mnożnik multimetrem: zmierz napięcie wejściowe i odczyt ADC i oblicz stosunek.

## A.3 Zasilanie czujników i modułów

| Odbiorca | Zasilanie | Źródło |
|---|---|---|
| ESP32 | 5 V przez USB od Pi | Przetwornica → Pi → USB |
| ToF ×4 | 3,3 V | ESP32 (3V3) |
| BNO085 | 3,3 V | ESP32 (3V3) |
| Enkodery ×2 | 5 V (zalecane) | Szyna 5 V na hubie |
| Lidar | 5 V przez adapter USB | Pi |
| Sterowniki G2 | 22,2–25,2 V | Akumulator po wyłączniku |
| Raspberry Pi 5 | 5 V przez GPIO | Przetwornica D36V50F5 |

## A.4 Kable silników i enkoderów (Pololu 37D)

Kolory żył kabla enkodera (zweryfikuj w karcie produktu): czerwony i czarny to zasilanie silnika, zielony to masa enkodera, niebieski to zasilanie enkodera (3,5–20 V), żółty i biały to kanały A i B.

## A.5 Zasada masy

Wszystkie masy łączą się w jednym punkcie („gwiazda"): przy zacisku GND sterowników i na hubie. Masy silnoprądowe (sterowniki) i sygnałowe prowadź osobno aż do tego punktu, żeby prądy silników nie zaburzały sygnałów.

# Dodatek B. Lista kontrolna przed każdą jazdą

- [ ] Akumulator naładowany, nieuszkodzony, mocno zapięty.
- [ ] Alarm napięcia podłączony lub ustawiony.
- [ ] Podłoga posprzątana (kable, skarpetki, kapcie).
- [ ] Przewody nie zahaczają o koła, nic nie wisi luźno.
- [ ] Zderzak sprawny (naciśnięcie zatrzymuje robota).
- [ ] Wyłącznik główny w zasięgu ręki.
- [ ] Pad połączony, przycisk dead-man działa.
- [ ] Pi uruchomione, SSH działa, zegar poprawny.
- [ ] `/safety/state` pokazuje stan prawidłowy.
- [ ] Prędkość maksymalna ustawiona (0,2 m/s w nowym środowisku).
- [ ] Autonomia wyłączona na starcie.
- [ ] Notatnik do zapisywania interwencji pod ręką.

Po jeździe:

- [ ] Wyłącz robota, odłącz akumulator, jeśli nie jedziesz dalej.
- [ ] Obejrzyj akumulator (temperatura, wzdęcia).
- [ ] Skopiuj nagrania i zapisz uwagi.
- [ ] Naładuj lub ustaw w tryb Storage.

# Dodatek C. Skrót listy zakupów i indeksów

Pełna lista (z cenami, uwagami i statusem) jest w arkuszu „Robot domowy – lista zakupów". Poniżej tylko główne elementy z indeksami.

| Element | Indeks / identyfikator |
|---|---|
| Silnik Pololu 37D 24 V 150:1 + enkoder | PLL-17550 (Pololu 4697) |
| Koło 90×10 mm | PLL-00454 (Pololu 1435) |
| Piasta aluminiowa 6 mm | PLL-01838 (Pololu 1999) |
| Mocowania silników 37D | PLL-02343 (Pololu 1084) |
| Kółko Ball Caster 1" | Pololu 2691 |
| Sterownik G2 24v13 | Pololu 2992 |
| Raspberry Pi 5 4 GB | RPI-23904 |
| Active Cooler | RPI-23925 |
| Przetwornica 5 V D36V50F5 | PLL-16392 |
| ESP32-S3-DevKitC-1-N8R8 | SOC-26547 |
| Czujnik ToF VL53L1X (Pololu 3415) | PLL-11842 |
| IMU BNO085 | Adafruit 4754 |
| Lidar LD19 / D500 | DFR-21991 |
| Mikrowyłącznik Omron D2HW-A221D | Allegro 18380389211 |
| Akumulator Ovonic 6S 2800 mAh | Allegro 19014274327 |
| Ładowarka ISDT 608AC | Allegro 19074376165 |
| Bezpieczniki 10 A | Allegro 16947991990 |
| Pleksi 4 mm 30×20 cm | Allegro 19157382382 |

Indeksy Botland dla elementów oznaczonych jako „do weryfikacji" w arkuszu mogą wymagać sprawdzenia w sklepie.


\newpage

# Dodatek D. Szablon płyty i współrzędne otworów

Plik `Szablon_plyty_A4_1do1.pdf` zawiera szablon płyty w skali 1:1 na jednej kartce A4 w poziomie. Przód robota jest po lewej stronie kartki. Drukuj w 100% (bez opcji „dopasuj do strony”) i sprawdź linijką pasek skali 100 mm. Jeśli drukarka ucina brzeg kartki, przesuń szablon przy cięciu: kontur płyty ma 5 mm marginesu u góry i u dołu.

![Szablon płyty (zmniejszony; do pracy użyj pliku PDF w skali 1:1)](rys/fig06_szablon_plyty.png){ width=100% }

**Układ współrzędnych:** u to odległość od przedniej krawędzi płyty, v to odległość od prawej burty (patrząc w kierunku jazdy). Płyta ma 260 mm (u) × 200 mm (v), narożniki zaokrąglone promieniem około 10 mm.

| Element | Położenie (mm) | Status |
|---|---|---|
| Oś kół | u = 76 | założenie projektowe |
| Raspberry Pi 5 | 4 otwory Ø2,7 (M2,5): u = 6,5 i 55,5; v = 107 i 165 | rozstaw 58 × 49 mm to standard Pi 5; sprawdź na płytce |
| Hub (płytka 70 × 90) | obrys u 3–73, v 6–94; otwory Ø3,2: u = 7 i 52; v = 10 i 90 | propozycja, dopasuj do płytki i dystansów |
| Silniki | obrys 37 × ~85: u 57,5–94,5; v 3–88 oraz 112–197 | długość zmierz na prawdziwym silniku z enkoderem |
| Mocowania silników | otwory wg wsporników | przyłóż wspornik i przenieś otwory |
| Przepusty kabli | 2 × Ø8: u = 76; v = 95 i 105 | orientacyjnie, kable z tyłu silników |
| Sterowniki G2 | obrysy u 103–149; v 6–39 oraz 161–194 | orientacyjnie |
| Słupek lidara | środek u = 121, v = 100 | otwory zależą od słupka |
| Akumulator 6S | obrys u 154–197, v 31–169 | zmierz akumulator |
| Szczeliny na rzep | 4 × 22 × 3: u = 149,5 i 198,5 (początek szczeliny); v 49–71 oraz 129–151 | pasek rzepowy 20 mm |
| Przetwornica 5 V | obrys u 209–231, v 126–169 | orientacyjnie |
| Wyłącznik + bezpiecznik | obrys u 209–231, v 29–77 | dopasuj do obudowy wyłącznika |
| Kółko podporowe | środek u = 237, v = 100 | otwory wg kółka |

Uwagi praktyczne:

- Śruby hubu po stronie silnika (u > 57,5) wypadałyby nad silnikiem, dlatego w szablonie otwory hubu są przesunięte do u = 7 i 52. Nie wkręcaj nigdzie śrub tak, żeby wystawały pod płytę w miejscu, gdzie stoi silnik: górna krawędź silnika jest tuż pod płytą.
- Zderzak z czujnikami ToF jest przed przednią krawędzią płyty i mocuje się go do własnych wsporników, więc nie ma go na szablonie. Otwory pod wsporniki zaznacz po dopasowaniu zderzaka.
- Wszystkie położenia wynikają z rysunku rozmieszczenia, który jest szkicem. Zawsze przyłóż prawdziwy element do szablonu przed wierceniem.
