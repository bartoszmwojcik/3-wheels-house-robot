---
title: "Robot domowy: książka montażowa i uruchomieniowa"
subtitle: "Od inwentaryzacji, przez montaż i sterowanie, po trening i uruchomienie sieci"
lang: pl-PL
---

# 0. Wstęp

## 0.1 Co budujemy

Mały robot kołowy, który jeździ po domu i ma się uczyć sterowania z naśladowania (imitation learning): człowiek prowadzi go padem, a sieć neuronowa uczy się powtarzać to samo na podstawie danych z czujników. Robot ma w końcu wykonywać proste instrukcje, na przykład „jedź do kuchni".

Założenia konstrukcyjne:

- brak schodów, progi do 2 cm,
- napęd różnicowy: dwa koła napędowe i jedno kółko podporowe z tyłu,
- płyta nośna z pleksi 4 mm, około 20 × 26 cm, silniki pod płytą,
- komputer pokładowy Raspberry Pi 5 (ROS2, SLAM, uruchamianie sieci) i sterownik niskiego poziomu ESP32-S3 (silniki, enkodery, czujniki, warstwa bezpieczeństwa),
- zasilanie z akumulatora LiPo 6S (22,2 V nominalnie, 25,2 V po naładowaniu),
- czujniki: lidar 2D 360°, cztery czujniki odległości ToF VL53L1X, IMU BNO085, cztery mikrowyłączniki w zderzaku.

## 0.2 Jak czytać tę książkę

Rozdziały idą w kolejności pracy. Nie przeskakuj do montażu, zanim nie zrobisz testów z rozdziału 2: każdy element sprawdzony osobno na stole oszczędza godzin szukania usterki w gotowym robocie.

Oznaczenia:

- **Ramka „Kontrola"**: warunek, który musi być spełniony, żeby iść dalej.
- **„Do sprawdzenia"**: informacja, której nie mogłem zweryfikować w dokumentacji w chwili pisania. Sprawdź ją w karcie produktu lub dokumentacji.
- Wszystkie wartości prądów, napięć i liczb pinów traktuj jako punkt wyjścia. Dokumentacja producenta zawsze wygrywa z tą książką.

## 0.3 Zasady bezpieczeństwa

To są zasady obowiązkowe, nie sugestie.

1. **LiPo to jedyny element, który może się zapalić.** Ładuj tylko w torbie ochronnej, na niepalnej podkładce, pod nadzorem i w pomieszczeniu bez łatwopalnych rzeczy w pobliżu. Nie ładuj w nocy.
2. **Nigdy nie zwieraj biegunów akumulatora.** Przy pierwszych pracach na przewodach XT60 trzymaj wtyk od akumulatora odłączony.
3. **Nie wypinaj i nie wpinaj zasilania pod obciążeniem.** Wyłączaj robota wyłącznikiem głównym.
4. **Pakiet spuchnięty, uszkodzony, z wgnieceniem lub z różnicą ogniw powyżej 0,1 V jest do utylizacji**, nie do dalszego używania.
5. **Bezpiecznik szklany 5×20 mm przy zwarciu LiPo może nie wyłączyć obwodu.** Akumulator o dużej wydajności prądowej potrafi dostarczyć setki amperów, a szklany bezpiecznik w oprawie nie jest przeznaczony do bezpiecznego przerywania takiego prądu stałego. W pierwszej wersji robota akceptujemy go, ale w rozdziale 7 jest opisany zalecany upgrade do bezpiecznika samochodowego ATC/ATO. Do tego czasu pamiętaj, że robot nie ma dobrego zabezpieczenia przed zwarciem, więc dbaj o porządek w przewodach.
6. **Zasilanie z bezpiecznego źródła przy pierwszych próbach.** Pierwsze włączenie wykonaj z zasilacza z ograniczeniem prądu (ISDT 608AC w trybie zasilacza, patrz 2.2), nie z akumulatora.
7. **Pierwsze jazdy tylko na podstawce** (koła w powietrzu), potem na oczyszczonej podłodze, z wyłącznikiem pod ręką.
8. **Nie zasilaj Raspberry Pi jednocześnie z przetwornicy 5 V i przez USB-C.** Wybierz jedno źródło w danym momencie.
9. **Okulary ochronne** przy cięciu i wierceniu pleksi oraz przy lutowaniu.
10. **Jeśli coś pachnie, grzeje się albo syczy: wyłącz, odłącz akumulator, odczekaj.** Dopiero potem szukaj przyczyny.

## 0.4 Schemat całości

```
              AKUMULATOR LiPo 6S (22,2 V / 25,2 V)
                       |  XT60
                 [bezpiecznik 10 A]
                       |
                 [wyłącznik główny]
                       |
         +-------------+-------------+
         |             |             |
   Sterownik L     Sterownik P    Przetwornica 5 V
   (G2 24v13)      (G2 24v13)     (D36V50F5)
         |             |             |
     Silnik L      Silnik P     Raspberry Pi 5  ---- USB ---> ESP32-S3
     + enkoder     + enkoder         |  |  |                    |
                                     |  |  +-- USB: gamepad     +-- ToF x4 (I2C + XSHUT)
                                     |  +----- USB: lidar LD19   +-- IMU BNO085 (I2C)
                                     +-------- Wi-Fi / SSH      +-- zderzak x4
                                                                 +-- pomiar napięcia akumulatora
```

Podział zadań: **ESP32 odpowiada za wszystko, co musi być szybkie i bezpieczne** (silniki, enkodery, zatrzymanie awaryjne). **Raspberry Pi odpowiada za wszystko, co jest „myśleniem"** (mapa, nawigacja, sieć). Jeśli Pi się zawiesi, ESP32 zatrzymuje robota samodzielnie, bo przestają przychodzić komendy.

\newpage

# 1. Inwentaryzacja wstępna

Cel: zanim cokolwiek włączysz, upewnij się, że masz wszystkie elementy, są nieuszkodzone i są tym, co zamówiłeś. Pełna lista zakupów jest w arkuszu „Robot domowy – lista zakupów". Ta część mówi, **jak** to sprawdzić.

## 1.1 Zasady przyjmowania paczek

- Rób zdjęcie każdej paczki przed otwarciem. Przy reklamacji to dowód.
- Rozpakuj i od razu porównaj z arkuszem: ilość, indeks, opis. Odznacz w kolumnie „Kupione" tylko to, co faktycznie przyszło.
- Oddziel elementy wrażliwe na ładunki elektrostatyczne (Pi, ESP32, czujniki, IMU) i trzymaj w woreczkach antystatycznych lub na papierze, nie na plastiku.
- Elementy z zamówień Allegro i Botland mają różne daty dostawy. Zrób sobie na wierzchu pudełka listę „czeka na" i skreślaj.

## 1.2 Lista kontrolna elementów

Każdą pozycję sprawdź wzrokowo i odnotuj ilość.

**Napęd**

- [ ] Silniki Pololu 4697 (37D, 150:1, 24 V, enkoder 64 CPR) ×2. Wał D-shaft 6 mm prosty, bez luzu bocznego. Kabel 6-żyłowy z wtykiem w komplecie.
- [ ] Koła 90×10 mm ×2 (czarne).
- [ ] Piasty aluminiowe 6 mm w zestawie 2 szt. i śruby.
- [ ] Mocowania silników 37D (2 szt.) z śrubami.
- [ ] Kółko podporowe (kulowe 1" Pololu 2691). Zwróć uwagę na jego wysokość, bo to ono decyduje o poziomie płyty.

**Sterowanie i zasilanie komputera**

- [ ] Raspberry Pi 5 4 GB, bez widocznych uszkodzeń, bez wygiętych złącz.
- [ ] Active Cooler (radiator z wentylatorem i taśmą termoprzewodzącą).
- [ ] Zasilacz Raspberry Pi 27 W USB-C (do stołu).
- [ ] Karta microSD Goodram 64 GB.
- [ ] ESP32-S3-DevKitC-1-N8R8 (sprawdź napis na module: N8R8).
- [ ] Przetwornica Pololu D36V50F5 (5 V).
- [ ] Sterowniki Pololu G2 24v13 ×2.

**Czujniki**

- [ ] Lidar 2D (LD19 / D500 STL-19P): sensor, przewód ZH1.5 i adapter USB z układem komunikacji, jeśli jest w zestawie.
- [ ] Czujniki ToF VL53L1X (Pololu 3415) ×4, piny w woreczku (do przylutowania).
- [ ] IMU BNO085 (Adafruit 4754), przewód STEMMA QT / Qwiic.
- [ ] Mikrowyłączniki Omron D2HW-A221D ×4.

**Zasilanie główne**

- [ ] Akumulator Ovonic LiPo 6S 2800 mAh, wtyk XT60, wtyk balansera. Powłoka bez wgnieceń i wzdęć.
- [ ] Ładowarka ISDT 608AC, przewód sieciowy, kabel balansera, jeśli był w zestawie.
- [ ] Torba ochronna LiPo.
- [ ] Alarm napięcia LiPo (tester ogniw z buzzerem).
- [ ] Wyłącznik główny kołyskowy 20 A.
- [ ] Oprawa bezpiecznika 5×20 mm z przewodami i bezpieczniki 10 A (10 szt.).
- [ ] Gniazdo XT60 z przewodem i wtyki XT60.
- [ ] Przewód silikonowy 14 AWG: czerwony i czarny (po 2 m). Przewód Recoil 16 AWG (2 m).

**Połączenia i mechanika**

- [ ] Płytka uniwersalna 70×90 mm.
- [ ] Listwy goldpin żeńskie 1×40 (10 szt.) ×2 oraz męskie.
- [ ] Przewody Dupont (zestaw 120 szt. i zestaw żeńsko-żeńskich 40 szt.).
- [ ] Płyta pleksi 4 mm 30×20 cm.
- [ ] Tuleje dystansowe mosiężne 25 mm (10 szt.), śruby i nakrętki M3.
- [ ] Mata piankowa PE 10 mm.
- [ ] Kabel USB-A – USB-C 1 m, opaski zaciskowe, pasek rzep.
- [ ] Gamepad przewodowy (Xbox 360 lub zgodny).

> **Kontrola:** jeśli nie masz któregoś elementu z listy, sprawdź w arkuszu, czy jest już zamówiony. Nie zaczynaj montażu, dopóki nie masz elementów z rozdziałów 2 i 3.1 (silniki, sterowniki, ESP32, Pi, akumulator, ładowarka, przetwornica).

## 1.3 Weryfikacja identyfikacji i wersji

Kilka elementów łatwo pomylić z podobnymi. Sprawdź:

| Element | Co sprawdzić | Dlaczego |
|---|---|---|
| Sterownik G2 | Napis „24v13" na płytce | Wersja 18v/24v ma różne maksymalne prądy |
| Silnik | Oznaczenie 150:1 i długość obudowy 73 mm | Przekładnia 19:1 jest dużo szybsza |
| ESP32 | „N8R8" na module | Od tego zależą wolne piny (patrz Dodatek A) |
| Raspberry Pi | Pi 5 (nie Pi 4) | Chłodzenie i złącze zasilania są inne |
| Wtyk akumulatora | XT60 (nie XT30) | Dopasowanie do przewodów |
| Gniazdo balansera | 7 pinów (6S) | Alarm i ładowarka |

## 1.4 Narzędzia

Sprawdź zakładkę „Narzędzia" w arkuszu: odznacz, co masz. Bez multimetru, lutownicy i podstawowych wkrętaków nie przechodź do rozdziału 2.

## 1.5 Dokumentacja robocza

Załóż jeden folder (lub repozytorium Git) na projekt z podkatalogami:

```
robot/
  dokumentacja/   (ta książka, zdjęcia montażu, schematy)
  firmware/       (kod ESP32)
  ros2_ws/        (pakiety ROS2)
  dane/           (nagrania do treningu, nie w Git)
  modele/         (wytrenowane sieci z wersjami)
```

Rób zdjęcia na każdym etapie montażu (rozdział 3). Okablowanie, które zdążyło się zakryć, trudno sobie później przypomnieć.

\newpage

# 2. Testy podstawowe elementów (przed montażem)

Cel: każdy element sprawdzony **osobno**, na stole, zanim trafi do robota. Wykonuj testy w tej kolejności. Przy każdym teście zapisz wynik w tabeli na końcu rozdziału.

## 2.1 Akumulator

**Narzędzia:** multimetr, alarm napięcia LiPo.

1. Sprawdź wzrokowo: brak wzdęć, uszkodzeń folii, przetarć przewodów.
2. Zmierz napięcie całego pakietu na wtyku XT60 (nie zwieraj!). Nowy pakiet jest zwykle wysłany częściowo naładowany, typowo około 3,8 V na ogniwo (22,8 V).
3. Podłącz alarm napięcia do wtyku balansera. Odczytaj napięcie każdego ogniwa.

> **Kontrola:** każde ogniwo między 3,6 a 4,2 V, a różnica między ogniwami nie większa niż 0,05 V. Jeśli któreś ogniwo ma poniżej 3,0 V lub różnica przekracza 0,1 V, nie ładuj i nie używaj pakietu.

4. Ustaw w alarmie próg około 3,5 V na ogniwo.

## 2.2 Ładowarka ISDT 608AC

**Do sprawdzenia:** dokładna obsługa menu zależy od wersji oprogramowania, więc korzystaj z instrukcji ładowarki.

1. Postaw ładowarkę, torbę z akumulatorem i podkładkę ognioodporną na niepalnej powierzchni.
2. Podłącz do ładowarki najpierw wtyk balansera, potem XT60.
3. Wybierz program: **LiPo, 6S, ładowanie z balansowaniem**. Ustaw prąd ładowania około 2 A. Nie ma sensu większego, bo wbudowany zasilacz daje 50 W.
4. Sprawdź na ekranie, że ładowarka widzi 6 ogniw.
5. Jeśli akumulator ma napięcie około 22,8 V, zakończ na ładowaniu do pełna dopiero wtedy, gdy będziesz go potrzebował do pierwszej jazdy. Do przechowywania ładowarka ma tryb „Storage" (około 3,8 V na ogniwo).

> **Kontrola:** ładowarka kończy ładowanie sama, każde ogniwo ma około 4,2 V, a pakiet jest tylko ciepły.

**ISDT jako zasilacz laboratoryjny.** Ładowarka ma tryb zasilacza (1–30 V, do 5 A, ograniczona mocą wbudowanego zasilacza). Przyda się w testach silników (2.4) i przy pierwszym włączeniu robota (3.10). Uwaga na rekuperację: przy gwałtownym hamowaniu silnik oddaje energię do zasilania. Zasilacz laboratoryjny nie przyjmuje jej tak jak akumulator, więc przy testach z zasilacza używaj łagodnych zmian prędkości.

## 2.3 Raspberry Pi 5

**Narzędzia:** czytnik microSD, komputer z Raspberry Pi Imager, monitor + klawiatura lub dostęp do sieci.

1. Zamontuj Active Cooler na Pi. Zdejmij folię z taśmy termoprzewodzącej, dociśnij radiator, podłącz kabel wentylatora do gniazda FAN.
2. W Raspberry Pi Imager wybierz system dla Pi 5. **Ubuntu Server 24.04 LTS (64-bit)** jest dobrym wyborem, jeśli planujesz ROS2 Jazzy, bo jest wspierany oficjalnie. W ustawieniach zaawansowanych ustaw nazwę hosta (np. `robot`), użytkownika, hasło, Wi-Fi, SSH i strefę czasową.
3. Włóż kartę, podłącz oficjalny zasilacz 27 W. Pierwsze uruchomienie trwa kilka minut.
4. Zaloguj się przez SSH: `ssh uzytkownik@robot.local`.
5. Zaktualizuj: `sudo apt update && sudo apt full-upgrade -y`, zrestartuj.
6. Sprawdź temperaturę i throttling: `vcgencmd measure_temp` oraz `vcgencmd get_throttled`.

> **Kontrola:** po kilku minutach pod lekkim obciążeniem temperatura poniżej 60°C, `get_throttled` zwraca `0x0`. Wentylator uruchamia się przy wyższej temperaturze.

**Zasilanie z GPIO.** W robocie Pi będzie zasilane z przetwornicy 5 V przez piny GPIO, a nie przez USB-C. W takim wypadku Pi nie negocjuje prądu i ogranicza prąd dla portów USB. Zadbaj o jedno z poniższych ustawień (dwie metody opisane w dokumentacji Raspberry Pi; sprawdź aktualny opis):

- ustaw w EEPROM bootloadera `PSU_MAX_CURRENT=5000` (komenda `sudo rpi-eeprom-config --edit`; na Ubuntu może być łatwiej ustawić to raz z kartą z Raspberry Pi OS),
- lub dodaj `usb_max_current_enable=1` w pliku konfiguracyjnym rozruchu.

Zrób to **teraz**, przy zasilaczu 27 W, żeby później nie szukać przyczyny braku zasilania urządzeń USB.

## 2.4 Silniki i enkodery (na stole, bez kół)

Test wymaga zasilania silnika, sterownika G2 i ESP32. Wykonaj go w dwóch krokach.

**Krok A: tylko silnik i zasilacz.**

1. Ustaw ISDT w trybie zasilacza na około 6 V, ograniczenie prądu około 1 A.
2. Podłącz czerwony i czarny przewód silnika (zasilanie) wprost do zasilacza, na krótko. Wał powinien się obracać, wolno, bo przekładnia ma 150:1.
3. Odwróć polaryzację: obrót w drugą stronę.

**Krok B: enkoder.** Kabel enkodera ma żyły o stałych kolorach (sprawdź kartę produktu): zasilanie silnika (czerwona i czarna), masa enkodera, zasilanie enkodera (3,5–20 V), kanały A i B. Zasil enkoder i patrz oscyloskopem lub analizatorem. Jeśli ich nie masz, sprawdź na etapie ESP32 (2.5) zliczając impulsy.

**Zalecane napięcie enkoderów.** Pololu podaje zasilanie enkodera 3,5–20 V. ESP32 ma wejścia 3,3 V i **nie toleruje 5 V**. Dlatego:

- **Wariant zalecany:** zasilaj enkodery z 5 V (z przetwornicy lub pinu 5V ESP32), a sygnały A i B podaj do ESP32 przez dzielniki napięcia (patrz Dodatek A). Dzielnik 1,8 kΩ (góra) i 3,3 kΩ (dół) daje z 5 V około 3,2 V.
- **Wariant testowy:** zasilaj enkodery z 3,3 V. Poniżej minimum producenta, ale często działa. Sprawdź, czy liczba impulsów na obrót się zgadza.

> **Kontrola:** jeden pełny obrót wału wyjściowego daje około 9600 impulsów przy dekodowaniu kwadraturowym x4 (64 impulsy na obrót silnika × przekładnia 150). Różnica między dwoma obrotami w jednym kierunku powinna być znikoma.

**Prędkość maksymalna.** Silnik bez obciążenia kręci wałem wyjściowym z prędkością około 68 obr./min. Koło 90 mm ma obwód około 0,283 m, więc teoretyczna prędkość maksymalna robota to około 0,32 m/s. To jest celowo wolno: wystarczy do pracy w pomieszczeniu i daje czas na reakcję zabezpieczeń. Pierwsze jazdy ograniczamy do 0,2 m/s.

## 2.5 Sterowniki G2 24v13

**Do sprawdzenia:** nazwy i działanie pinów (PWM, DIR, SLP, FLT, CS) w karcie produktu Pololu.

1. Połącz sterownik z ESP32 wg Dodatku A (testowo na płytce prototypowej lub przewodami Dupont).
2. Zasil sterownik z zasilacza ISDT, napięcie 12 V, ograniczenie prądu 1 A. (Maksymalne napięcie sterownika to 40 V, a 6S ma 25,2 V, więc zapas jest.)
3. Wgraj prosty program testowy na ESP32 (blink + PWM). Przy małym wypełnieniu (np. 10%) silnik powinien się powoli kręcić. Zmiana pinu DIR zmienia kierunek.
4. Sprawdź SLP: niski stan wyłącza wyjścia, wysoki je włącza.
5. Sprawdź FLT: stan niski oznacza błąd (zwarcie, przegrzanie, zbyt niskie napięcie).

> **Kontrola:** silnik reaguje płynnie na PWM w obu kierunkach, sterownik się nie nagrzewa nadmiernie przy małym obciążeniu.

## 2.6 Przetwornica 5 V (D36V50F5)

1. Podłącz wejście do zasilacza ISDT (np. 24 V, ograniczenie prądu 1–2 A).
2. Zmierz napięcie na wyjściu 5 V bez obciążenia. Potem podłącz obciążenie, np. rezystor mocy 10 Ω / 5 W (około 0,5 A przy 5 V), i zmierz ponownie.

> **Kontrola:** 5,0 V (±0,1 V) bez obciążenia i pod obciążeniem. Jeśli przetwornica ma regulację lub zworkę, ustaw dokładnie 5,0 V przed podłączeniem Pi.

Nie podłączaj Pi do przetwornicy, zanim napięcie nie zostanie zmierzone i nie będzie poprawne.

## 2.7 ESP32-S3

1. Zainstaluj środowisko: PlatformIO (zalecane) lub Arduino IDE z obsługą ESP32.
2. Podłącz ESP32 przez port USB-C opisany jako „USB". Wgraj program migający wbudowaną diodą (uwaga: dioda RGB jest na jednym z pinów, który zostawiamy nieużywany, patrz Dodatek A).
3. Otwórz monitor portu szeregowego. Wypisz `Hello`.
4. Przetestuj I2C: program skanujący magistralę (adresy urządzeń). Zrobisz to dopiero po podłączeniu czujników (2.8, 2.9).

## 2.8 Czujniki ToF VL53L1X

Wszystkie moduły mają ten sam adres I2C (0x29), więc przy czterech czujnikach każdy musi mieć własny pin XSHUT: przy starcie wyłączamy wszystkie, potem włączamy po kolei i nadajemy adresy.

1. Przylutuj piny do każdego modułu (kołki od strony pinów opisanych na płytce).
2. Podłącz jeden moduł: VIN do 3,3 V, GND, SDA, SCL.
3. Skan I2C: powinien pojawić się adres 0x29.
4. Wgraj bibliotekę Pololu VL53L1X i przykład „Continuous". Mierz do przeszkody na 10, 30 i 100 cm.
5. Powtórz osobno dla każdego z czterech modułów.
6. Test adresowania (kod szkieletowy):

```cpp
// Szkielet. Piny XSHUT w tablicy, adresy 0x30..0x33.
for (int i = 0; i < 4; i++) { pinMode(xshut[i], OUTPUT); digitalWrite(xshut[i], LOW); }
delay(10);
for (int i = 0; i < 4; i++) {
  pinMode(xshut[i], INPUT);        // zwolnij XSHUT: moduł ma pull-up
  delay(10);
  sensor[i].setTimeout(500);
  if (!sensor[i].init()) { /* błąd modułu i */ }
  sensor[i].setAddress(0x30 + i);
  sensor[i].setDistanceMode(VL53L1X::Medium);
  sensor[i].setMeasurementTimingBudget(33000);
  sensor[i].startContinuous(50);
}
```

> **Kontrola:** skan I2C pokazuje cztery adresy 0x30–0x33, a każdy czujnik mierzy dystans zgodnie z linijką w granicach kilku centymetrów. Pomiar do ciemnych, matowych powierzchni jest słabszy, a do przezroczystych szkieł niewiarygodny.

Pole widzenia czujnika to około 27°. Pamiętaj, że ToF nie widzi cienkich nóg krzeseł bezpośrednio na boku, dlatego uzupełnia go lidar.

## 2.9 IMU BNO085

1. Zasil z 3,3 V, podłącz SDA i SCL.
2. Skan I2C: domyślny adres to 0x4A (0x4B po zmianie zworki).
3. Użyj biblioteki Adafruit BNO08x. Odczytaj wektor rotacji (rotation vector) i prędkość kątową.
4. Obracaj płytką w dłoni: kąt obrotu powinien się zgadzać z rzeczywistym.

**Do sprawdzenia:** BNO085 wymaga prawidłowej obsługi rozciągania zegara I2C (clock stretching). Jeśli odczyt się zawiesza, zmniejsz częstotliwość I2C do 100 kHz lub użyj trybu UART-RVC, który Adafruit opisuje na stronie produktu.

> **Kontrola:** stabilny odczyt orientacji przy 50 Hz bez zawieszeń przez kilka minut.

## 2.10 Lidar LD19

1. Podłącz sensor przez adapter USB do komputera z Linuksem lub do Pi. Zasilanie 5 V z USB wystarcza do testu, ale w robocie lidar dostanie 5 V z Pi (przez adapter) lub z przetwornicy.
2. Sprawdź, czy pojawia się urządzenie `/dev/ttyUSB0` (komenda `ls /dev/ttyUSB*`).
3. Uruchom sterownik ROS2 producenta (pakiet `ldlidar_stl_ros2`) i podgląd w RViz (patrz rozdział 4).
4. Obróć lidar w dłoni lub postaw na stole w środku pokoju: powinien rysować kontury ścian.

**Do sprawdzenia:** prędkość transmisji (typowo 230400 b/s) i obsługa pinu PWM opisane są w dokumentacji zestawu. Zwykle sensor sam kontroluje obroty, jeśli pin PWM podłączysz zgodnie z instrukcją.

> **Kontrola:** pełny obrót 360° bez dużych dziur, stała częstotliwość około 10 Hz, odległości zgodne z miarą taśmową w granicach kilku centymetrów.

## 2.11 Wyłącznik, bezpiecznik, przewody

1. Zmontuj na stole (bez akumulatora) łańcuch: XT60 → bezpiecznik → wyłącznik → wyjście. Użyj przewodu 14 AWG.
2. Multimetrem w trybie ciągłości sprawdź, że wyłącznik w pozycji „wł." daje ciągłość, a w „wył." nie.
3. Sprawdź ciągłość bezpiecznika.
4. Sprawdź polaryzację wtyku XT60: czerwony przewód do bieguna plus (zgodnie z oznaczeniem na wtyku).
5. Podłącz obciążenie testowe (żarówka 24 V lub rezystor mocy) i zasil łańcuch z zasilacza ISDT (ograniczenie prądu 1–2 A). Obciążenie powinno działać, a przewody pozostać chłodne.

> **Kontrola:** brak spadku napięcia większego niż około 0,1 V na wyłączniku i bezpieczniku przy testowym prądzie.

## 2.12 Mikrowyłączniki zderzaka

1. Multimetrem w trybie ciągłości sprawdź styki: COM–NO ma ciągłość po naciśnięciu dźwigni, COM–NC przed naciśnięciem.
2. Później (5.8 i Dodatek A) każdy trafi na wejście ESP32 z podciąganiem i będzie zwierał do masy.

## 2.13 Tabela wyników

Wypełnij przed przejściem dalej.

| Element | Test | Wynik | OK? |
|---|---|---|---|
| Akumulator | Napięcie ogniw (V) | | |
| Ładowarka | Pełne ładowanie 6S | | |
| Raspberry Pi 5 | Temp. po 5 min, `get_throttled` | | |
| Silnik L | Obrót, impulsy/obr. | | |
| Silnik P | Obrót, impulsy/obr. | | |
| Sterownik L | PWM, DIR, SLP | | |
| Sterownik P | PWM, DIR, SLP | | |
| Przetwornica 5 V | Napięcie bez obc. / z obc. | | |
| ESP32-S3 | Wgranie programu | | |
| ToF 1–4 | Adresy, pomiar | | |
| IMU BNO085 | Odczyt orientacji | | |
| Lidar LD19 | Skan 360° | | |
| Wyłącznik + bezpiecznik | Ciągłość, spadek | | |
| Mikrowyłączniki 1–4 | Ciągłość | | |

Jeśli któryś test nie przechodzi, rozwiąż problem teraz, zanim element zostanie przykręcony do robota.
