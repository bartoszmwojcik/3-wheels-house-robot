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
\newpage

# 3. Składanie robota

Montaż jest podzielony na dziesięć etapów. Po każdym etapie jest **kontrola**: nie przechodź dalej, jeśli się nie zgadza. Rób zdjęcia po każdym etapie.

## 3.0 Układ robota (widok z góry)

Poniższe rysunki pokazują złożonego robota. Numery części są takie same na wszystkich rysunkach i mają legendę przy rysunku 1.

![Widok z góry z numerami części](rys/fig01_gora.png){ width=88% }

![Widok z boku (przód po lewej)](rys/fig02_bok.png){ width=88% }

![Widok z przodu](rys/fig03_przod.png){ width=80% }

![Widok z góry z wymiarami w mm, liczonymi od przodu płyty](rys/fig04_wymiary.png){ width=85% }

![Wizualizacja przestrzenna (rzut izometryczny). Kolory i kształty części są przybliżone.](rys/fig05_izometria.png){ width=90% }

Rysunki są schematyczne: wymiary i położenia pochodzą z mojego szkicu rozmieszczenia, nie z pomiaru prawdziwych części. Traktuj je jako punkt wyjścia i sprawdź na stole przed wierceniem (patrz 3.1 oraz Dodatek D).

Przybliżone wymiary i położenia (do weryfikacji na stole):

- płyta: około 26 cm (długość) × 20 cm (szerokość),
- oś kół: około 5–6 cm przed środkiem płyty,
- akumulator: tuż za osią (środek ciężkości między osią kół a kółkiem podporowym),
- kółko podporowe: przy tylnej krawędzi,
- całkowita szerokość z kołami: około 21–22 cm (zależy od dokładnego ułożenia silników).

## 3.1 Przygotowanie

**Czas:** około godziny.

1. Wydrukuj **szablon 1:1** płyty 26 × 20 cm (plik `Szablon_plyty_A4_1do1.pdf`, Dodatek D; drukuj w 100%, bez dopasowania do strony, i sprawdź linijką pasek skali 100 mm). Szablon mieści się na jednej kartce A4 w poziomie. Połóż na nim silniki z mocowaniami, kółko podporowe, akumulator, Raspberry Pi, płytkę uniwersalną, lidar. Obrysy na szablonie to propozycja: przesuwaj elementy, aż układ będzie rozsądny, i dopiero wtedy zaznaczaj otwory.
2. Zmierz kółko podporowe i przyszłe położenie płyty względem podłogi (patrz 3.3). To ustala wysokość tulejek pod kółkiem.
3. Przygotuj drobne mocowania. **Raspberry Pi 5, lidar i inne moduły mają otwory M2,5 lub M2, nie M3.** Sprawdź w kartach produktów, jakie śruby i tulejki potrzebuje każdy moduł, i uzupełnij zestaw przed montażem (dodałem to do listy zakupów).

> **Kontrola:** wszystkie elementy mieszczą się na szablonie, a wyznaczone położenie osi i akumulatora zapewnia równowagę: środek ciężkości między osią a kółkiem.

## 3.2 Płyta nośna

**Czas:** 1–2 godziny. **Okulary ochronne obowiązkowe.**

1. Zaznacz na pleksi linię cięcia: docelowo około 20 × 26 cm z płyty 30 × 20 cm. Cięcie w dłuższym boku: z 30 cm zostaje około 26 cm.
2. Pleksi tnie się nacinając nożykiem do pleksi (skryber) po kilka razy wzdłuż linii (z liniałem), potem łamie na krawędzi stołu, albo piłą włosową. Zdejmij folię ochronną dopiero po cięciu i wierceniu.
3. Zaokrąglij narożniki pilnikiem i zeszlifuj krawędzie papierem ściernym. Ostre narożniki to ryzyko dla kabli i palców.
4. Przenieś szablon na pleksi (przyklej go taśmą malarską do osłonowej folii i przekłuj punkty ostrym punktakiem) i zaznacz otwory: mocowania silników, kółko podporowe, tuleje pod Pi i hub, słupek lidara, zderzak, otwory na przeprowadzenie kabli, pasek rzep akumulatora (dwie szczeliny lub cztery otwory).
5. Wierć w pleksi **wiertłem do plastiku** lub zwykłym z ostrzem o małym kącie, na małych obrotach. Podkładaj kawałek drewna pod spodem. Zacznij od wiertła 2 mm, potem docelowo 3,2 mm pod M3. Przyklej taśmę malarską w miejscu otworu, żeby pleksi nie pękło.
6. Nie dokręcaj śrub M3 na siłę, bo pleksi pęka wokół otworu.

> **Kontrola:** wszystkie otwory są na miejscu, krawędzie gładkie, brak pęknięć.

## 3.3 Silniki, koła i kółko podporowe

**Czas:** około godziny.

1. Zamontuj piasty na wałach silników (D-shaft 6 mm). Dokręć śrubę ustalającą na płaskiej części wału. Warto dać kroplę kleju do gwintów (średniej siły) na śrubę ustalającą.
2. Przykręć koła do piast śrubami z zestawu.
3. Przykręć mocowania do silników, a silniki do płyty od spodu (zgodnie ze szablonem). Silniki mają być współosiowe i symetryczne względem środka szerokości.
4. Zamontuj kółko podporowe z tyłu. Jeśli jest za niskie lub za wysokie względem osi, dodaj tuleje dystansowe, żeby płyta była **pozioma** na podłodze.
5. Postaw robota na podłodze (bez elektroniki) i sprawdź: płyta pozioma, koła w jednej linii, brak otarć o płytę.
6. Przetestuj próg: wjedź kołem i kółkiem na deskę o wysokości 2 cm. Kółko kulowe 1" może zahaczyć i się zaciąć: jeśli tak, wymień na kółko skrętne o większej średnicy (50–60 mm).

> **Kontrola:** robot toczy się swobodnie, płyta pozioma, próg 2 cm do przejechania ręcznie, bez zahaczenia. Jeśli kółko zawadza o próg, rozwiąż to teraz.

**Środek ciężkości:** połóż tymczasowo akumulator i Pi na swoich miejscach. Popchnij robota do przodu i hamuj gwałtownie. Jeśli unosi się tył, przesuń akumulator do przodu (bliżej osi); jeśli przechyla się do przodu, w stronę kółka.

## 3.4 Okablowanie zasilania

**Czas:** około 2 godzin. **Akumulator odłączony przez cały etap.**

Schemat (grubość: przewody 14 AWG silikonowe):

```
 XT60 (gniazdo) --+-- czerwony --> [bezpiecznik 10 A] --> [wyłącznik] --> szyna +
                  |
                  +-- czarny  ---------------------------------------> szyna -
 
 szyna + : sterownik L (VIN), sterownik P (VIN), przetwornica 5 V (VIN)
 szyna - : sterownik L (GND), sterownik P (GND), przetwornica 5 V (GND)
```

1. Przylutuj wtyk XT60 z przewodami (gniazdo z przewodem z zestawu) lub zacisk. Czerwony do plusa, czarny do minusa. Ogrzej lut i zabezpiecz rurką termokurczliwą. Sprawdź polaryzację multimetrem zanim cokolwiek podłączysz.
2. Zamontuj oprawę bezpiecznika na płycie. Zrób wejście od plusa akumulatora przez bezpiecznik, potem do wyłącznika. Wyłącznik zamocuj tak, żeby był łatwo dostępny z zewnątrz (np. na tylnej krawędzi).
3. Za wyłącznikiem zrób **rozdzielnik**: lutem połącz przewód plus z trzema odnogami (sterownik L, sterownik P, przetwornica). To samo dla minusa. Zabezpiecz lutowania rurką termokurczliwą. Zostaw luz przewodu.
4. Rozważ kondensator elektrolityczny (np. 470 µF / 35 V lub więcej) równolegle do zasilania **każdego** sterownika, blisko zacisków VIN/GND: stabilizuje napięcie przy skokach prądu i chroni przed przepięciami przy hamowaniu. Zwróć uwagę na polaryzację kondensatora. (Dodałem do listy zakupów.)
5. Poprowadź przewody przy płycie i zabezpiecz opaskami zaciskowymi, z zapasem na ruch.

> **Kontrola:** multimetr: ciągłość wszędzie, gdzie ma być; brak ciągłości między plusem a minusem (brak zwarcia, wyłącznik wł. i wył.). Napięcie z zasilacza 12 V na szynie plus po włączeniu wyłącznika.

## 3.5 Hub: płytka uniwersalna

**Czas:** 2–3 godziny. Tu zapada najwięcej ryzyka pomyłek, więc pracuj powoli i według Dodatku A.

Hub to płytka 70 × 90 mm, na której:

- siedzi ESP32-S3 w dwóch żeńskich listwach goldpin,
- są złącza (męskie listwy goldpin) na: 2 silniki/sterowniki, 2 enkodery, 4 czujniki ToF, IMU, 4 mikrowyłączniki, zasilanie 3,3 V, 5 V i masę,
- są elementy pasywne: dzielniki napięcia na sygnałach enkoderów, dzielnik pomiaru napięcia akumulatora, ewentualne podciągania I2C.

Kolejność:

1. Rozmieść elementy na płytce na sucho. Antena ESP32 powinna wystawać poza krawędź lub być z dala od przewodów silnikowych.
2. Przylutuj żeńskie listwy pod ESP32. Przed wpięciem modułu **sprawdź, czy rozstaw jest dobry** (wpięty moduł ma wejść bez siły).
3. Przylutuj listwy złącz dla czujników, silników itd.
4. Poprowadź szynę 3,3 V, szynę 5 V i masę wzdłuż płytki grubszym przewodem. Masa jest wspólna w jednym punkcie („gwiazda").
5. Wlutuj dzielniki: dla każdego z 4 sygnałów enkoderów 1,8 kΩ (do sygnału z enkodera) i 3,3 kΩ (do masy), punkt środkowy do GPIO. Dla pomiaru akumulatora: 100 kΩ w górę, 12 kΩ w dół, środek do GPIO oraz kondensator 100 nF do masy na wejściu ADC (patrz Dodatek A).
6. Wykonaj połączenia pod płytką krótkimi odcinkami przewodu. Zaznacz markerem lub etykietą na płytce, który przewód idzie gdzie.
7. Przed włożeniem ESP32: multimetrem sprawdź brak zwarcia między 3,3 V, 5 V i masą oraz poprawność każdego połączenia z Dodatku A.

> **Kontrola:** brak zwarć między szynami; wszystkie połączenia zgodne z tabelą pinów. Dopiero wtedy włóż ESP32.

## 3.6 ESP32, sterowniki i enkodery

**Czas:** około godziny.

1. Zamocuj sterowniki G2 na tulejach nad silnikami lub przy płycie, z dala od Pi. Silniki są hałaśliwe elektrycznie, więc trzymaj kable silników z dala od kabli sygnałowych i czujników.
2. Połącz wyjścia sterowników (OUTA, OUTB) z przewodami silników (czerwony i czarny). Zapisz, które to lewy i prawy silnik oraz który przewód jest „A", a który „B". Kierunek obrotu ustawisz później w oprogramowaniu.
3. Podłącz sygnały sterujące (PWM, DIR, SLP, FLT, CS) do huba zgodnie z Dodatkiem A.
4. Podłącz kable enkoderów (6 żył): zasilanie i masa enkodera, A i B do huba przez dzielniki.
5. Wgraj na ESP32 testowy program (z 2.5) i sprawdź każdy silnik na podstawce ze stałym napięciem z zasilacza ISDT (nie z akumulatora).

> **Kontrola:** oba silniki reagują na PWM i DIR, oba enkodery zliczają impulsy w odpowiednim kierunku (dodatnie przy jeździe do przodu) po ewentualnej korekcie w oprogramowaniu.

## 3.7 Raspberry Pi i przetwornica 5 V

**Czas:** około godziny. **Pierwsze zasilanie Pi z przetwornicy tylko wtedy, gdy 2.6 zostało zrobione.**

1. Zamocuj Pi na tulejach M2,5 nad płytą. Zostaw dostęp do portów USB, złącza microSD, wentylatora i portów po bokach.
2. Przylutuj przewody od wyjścia przetwornicy 5 V do pinów 5 V i GND na złączu GPIO Pi (zalecane są piny 2 lub 4 dla 5 V i 6 dla GND). Zrób to przewodem o przekroju co najmniej 20 AWG, krótkim.
3. **Nie podłączaj zasilacza USB-C razem z przetwornicą.** Jeśli chcesz testować przy zasilaczu 27 W, odłącz przetwornicę od GPIO.
4. Połącz Pi z ESP32 kablem USB (z portu USB Pi do portu USB-C „USB" na ESP32). Kabel tej samej długości co w robocie, nie zbyt luźny.
5. Podłącz lidar przez adapter USB do Pi, gamepad do drugiego portu USB.

> **Kontrola:** zasilanie przetwornicą: Pi startuje, wentylator się kręci, ESP32 jest rozpoznawane jako urządzenie szeregowe (`ls /dev/ttyACM*`), lidar jako `/dev/ttyUSB*`.

## 3.8 Czujniki: lidar, ToF, IMU, zderzak

**Czas:** 2–3 godziny.

**Lidar.** Zamocuj na słupku (tuleje dystansowe lub aluminiowy pręt) na środku robota **powyżej wszystkich elementów**, tak żeby żadna część robota nie zasłaniała pola 360° na wysokości skanowania. Skan ma być poziomy. Sprawdź w dokumentacji, gdzie jest „przód" lidara (znacznik na obudowie), i wyrównaj do przodu robota. Zaplanuj odstęp od Pi i innych elementów, żeby przewód lidara nie wisiał luźno.

**ToF (4 sztuki).** Zamocuj w dolnej części przodu robota, na wysokości około 4–8 cm nad podłogą (wysoko niewiele widzą, nisko zasłaniają je kółka i zderzak):

- ToF 1 i 2: do przodu, z lekkim rozchyleniem (około ±12° od osi),
- ToF 3 i 4: pod kątem około ±45° do przodu (lewy i prawy przód), żeby widzieć narożniki.

Zadanie ToF: widzieć niskie przeszkody, które lidar (poziom skanowania wyżej) omija: krawędzie mebli, nogi krzeseł, rzeczy leżące na podłodze. Przylutowane piny kierują kabel do tyłu. Każdy moduł ma własny przewód XSHUT do huba.

**IMU.** Zamocuj w pobliżu środka robota, z dala od silników i przewodów prądowych (zakłócenia magnetometru), płasko, osie zgodne z osiami robota. Zapisz, jak jest zorientowany (której osi odpowiada „przód").

**Zderzak.** Z paska pleksi (z odpadu) i pianki PE zrób przedni zderzak: pasek przymocowany do płyty przez elastyczne elementy (pianka), tak żeby pod naciskiem cofał się o kilka milimetrów i naciskał dźwignie mikrowyłączników L i P. Dwa mikrowyłączniki z tyłu (L i P) podobnie, gdyby robot cofając uderzył w przeszkodę. Piankę dociśnij do paska i płyty paskami taśmy dwustronnej lub opaskami.

> **Kontrola:** każdy czujnik przymocowany pewnie, kabel nie dotyka silników ani kół, lidar ma wolny skan, zderzak naciska styki, a po zwolnieniu wraca.

## 3.9 Porządkowanie i przegląd

**Czas:** około godziny.

1. Poprowadź wszystkie przewody, spnij opaskami, zostaw zapas na ruch zderzaka.
2. Oznacz przewody: etykiety lub markerem na końcach (silnik L, silnik P, enkoder L itd.).
3. Przejrzyj całe okablowanie z Dodatkiem A. Dotknij każdego lutu: czy nie ma zimnych lutów.
4. Sprawdź, że żaden przewód nie zahacza o koła.
5. Sprawdź wzrokowo wszystkie połączenia zasilania. Multimetrem: ciągłość i brak zwarcia między plusem a minusem.
6. Wykonaj zdjęcia z każdej strony. Zapisz w dokumentacji, gdzie co jest.

> **Kontrola:** brak zwarcia na szynie zasilania, żaden przewód nie dotyka ruchomych części, zdjęcia zrobione.

## 3.10 Pierwsze uruchomienie na podstawce

**Wszystkie koła w powietrzu.** Podstaw robota na pudełku lub klockach tak, żeby koła i kółko nie dotykały podłoża.

1. **Zasilanie z zasilacza (nie z akumulatora):** ISDT w trybie zasilacza, napięcie 22–24 V, ograniczenie prądu około 1–2 A. Podłącz do gniazda XT60 robota. Włącz wyłącznik.
2. Patrz na wyświetlacz zasilacza: prąd spoczynkowy powinien być kilkaset miliamperów (Pi 5 uruchamiający się i sensory). Jeśli ograniczenie prądu zadziała lub napięcie spada, natychmiast wyłącz.
3. Odczekaj uruchomienie Pi, połącz się przez SSH.
4. Uruchom ESP32 w trybie testowym, sprawdź każdy czujnik: ToF (4 adresy), IMU, mikrowyłączniki, pomiar napięcia (powinien pokazywać napięcie zasilacza).
5. Uruchom silniki bardzo wolno (kilka procent PWM) w obu kierunkach. Kierunek obrotu w przód ustaw w oprogramowaniu (zamiana znaku PWM lub DIR).
6. Sprawdź wyłącznik główny: w trakcie obrotu silników wyłącz, silniki mają się zatrzymać natychmiast.
7. Dopiero po przejściu wszystkiego powyższego zamień zasilacz na akumulator. Pierwsze włączenie z akumulatora rób nadal na podstawce i z ręką przy wyłączniku.

> **Kontrola:** wszystkie czujniki zgłaszają dane, silniki kręcą się w obu kierunkach tak, że „do przodu" oznacza obrót do przodu, wyłącznik zatrzymuje wszystko. Dopiero teraz przejdź do rozdziału 4.
\newpage

# 4. Sterowanie

Ten rozdział opisuje oprogramowanie niskiego poziomu (ESP32), połączenie z ROS2, teleoperację, kalibrację i mapowanie. Kody w książce są **szkieletami**: pokazują strukturę i kluczowe wywołania, ale nie zostały uruchomione na Twoim sprzęcie. Traktuj je jako punkt wyjścia i sprawdzaj w dokumentacji bibliotek aktualne nazwy funkcji.

## 4.1 Architektura oprogramowania

```
 [Gamepad] --USB--> Pi: joy_node -> teleop_twist_joy --+
                                                      v
 [Sieć neuronowa: policy_node] ---------------->  twist_mux  --> /cmd_vel
                                                      |
 Pi 5 (Ubuntu 24.04, ROS2 Jazzy)                       v
   micro_ros_agent <----- USB (szeregowo) -----> ESP32-S3 (micro-ROS)
   ldlidar driver  <----- USB ----- lidar         |  PID prędkości kół
   EKF (odom+IMU)                                 |  warstwa bezpieczeństwa
   SLAM Toolbox / Nav2 (opcjonalnie)              |  silniki, enkodery, ToF, IMU, zderzak
```

Zasada: **ESP32 jest ostatnią linią obrony.** Niezależnie od tego, co przyśle Pi lub sieć, ESP32 zatrzymuje robota, gdy zderzak zadziała, odległość z przodu jest za mała, komendy przestaną napływać lub napięcie akumulatora spadnie.

## 4.2 Przygotowanie Raspberry Pi

**Do sprawdzenia:** nazwy pakietów i polecenia instalacji zmieniają się z wersjami. Zawsze zerknij do oficjalnej instrukcji instalacji ROS2 Jazzy (docs.ros.org).

1. System: Ubuntu Server 24.04 (ustawiony w 2.3).
2. Zainstaluj ROS2 Jazzy zgodnie z oficjalną instrukcją (wariant `ros-base`, bez interfejsu graficznego).
3. Dodatkowe pakiety (nazwy typowe, sprawdź w apt):

```
ros-jazzy-navigation2  ros-jazzy-nav2-bringup  ros-jazzy-slam-toolbox
ros-jazzy-robot-localization  ros-jazzy-joy  ros-jazzy-teleop-twist-joy
ros-jazzy-twist-mux  ros-jazzy-xacro  ros-jazzy-robot-state-publisher
ros-jazzy-micro-ros-agent  ros-jazzy-rmw-cyclonedds-cpp
ros-jazzy-rosbag2-storage-mcap
```

Jeśli `ros-jazzy-micro-ros-agent` nie jest dostępny, zbuduj agenta ze źródeł (repozytorium micro-ROS/micro-ROS-Agent) w osobnym obszarze roboczym.

4. Dodaj użytkownika do grupy `dialout`, żeby mieć dostęp do portów szeregowych: `sudo usermod -aG dialout $USER` i wyloguj się.
5. Ustaw stałe nazwy urządzeń (reguły udev): `/dev/esp32` dla ESP32 (po identyfikatorze producenta i produktu) i `/dev/ldlidar` dla adaptera lidara. Dzięki temu po restarcie numeracja `ttyACM0`/`ttyUSB0` nie sprawi niespodzianek. Identyfikatory znajdziesz poleceniem `udevadm info -a -n /dev/ttyACM0`.
6. Sieć: ustaw ten sam `ROS_DOMAIN_ID` na Pi i na komputerze. Dla stabilności na Wi-Fi wybierz Cyclone DDS: `export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`. Komputer z RViz łącz przez Wi-Fi 5 GHz.
7. **Czas:** Pi nie ma baterii RTC, więc po starcie bez sieci czas jest błędny. W sieci domowej usługa NTP (chrony lub systemd-timesyncd) ustawia go w kilka sekund. Sprawdź `timedatectl`. Znaczniki czasu w nagraniach zależą od poprawnego zegara.

## 4.3 Firmware ESP32

### 4.3.1 Projekt

Używamy PlatformIO i biblioteki `micro_ros_platformio` z transportem szeregowym przez USB. Przykładowa konfiguracja (**do sprawdzenia** w README biblioteki: wspierane dystrybucje ROS2 i ustawienia dla ESP32-S3):

```
[env:esp32s3]
platform = espressif32
board = esp32-s3-devkitc-1
framework = arduino
board_build.arduino.memory_type = qio_opi
build_flags = -DARDUINO_USB_MODE=1 -DARDUINO_USB_CDC_ON_BOOT=1
lib_deps =
    https://github.com/micro-ROS/micro_ros_platformio
    pololu/VL53L1X
    adafruit/Adafruit BNO08x
board_microros_distro = jazzy
board_microros_transport = serial
```

Jeśli micro-ROS dla Jazzy na ESP32-S3 sprawia problemy (brak wsparcia lub niestabilność transportu USB), masz dwie drogi:

- **Plan B 1:** uruchom ROS2 Humble w kontenerze Docker na Pi (agent i węzły), a firmware zbuduj dla Humble.
- **Plan B 2:** zamiast micro-ROS napisz prosty protokół tekstowy lub binarny po USB (komendy prędkości w jedną stronę, pakiety danych w drugą) i mały węzeł mostkujący w Pythonie na Pi. To mniej elegancki, ale bardzo odporny wariant.

### 4.3.2 Moduły firmware

| Moduł | Zadanie | Parametry |
|---|---|---|
| Silniki | PWM + DIR dla dwóch sterowników G2 | 20 kHz, 10 bit; SLP jako wyłącznik |
| Enkodery | Zliczanie sprzętowe (PCNT) w trybie x4 | około 9600 impulsów na obrót koła |
| Regulator prędkości | PI dla każdego koła, pętla 100 Hz | z członem wyprzedzającym |
| Kinematyka | Prędkość ogólna → prędkości kół | rozstaw kół `b` zmierzony |
| Odometria | Pozycja x, y, θ z impulsów | publikacja 50 Hz |
| ToF | 4 czujniki, adresy 0x30–0x33 | pomiar ciągły 20 Hz |
| IMU | Rotation vector + żyroskop | 50 Hz |
| Zderzak | 4 wejścia z podciąganiem | przerwania + filtr drgań styków |
| Bateria | Pomiar napięcia (dzielnik + ADC) | 1 Hz, filtr średniej |
| Bezpieczeństwo | Maszyna stanów (poniżej) | nadrzędna wobec komend |

### 4.3.3 Kinematyka i regulator

Dla napędu różnicowego z rozstawem kół `b` i promieniem koła `r`:

```
v_L = v - ω · b / 2        (prędkość lewego koła)
v_R = v + ω · b / 2        (prędkość prawego koła)
```

Prędkość koła z enkodera: `v = (Δ impulsów / impulsów_na_obrót) · 2π r / Δt`.

Regulator PI dla każdego koła, wyjście = wyprzedzenie (proporcjonalne do zadanej prędkości) + PI na uchybie. Dodaj ograniczenie przyspieszenia (np. 0,5 m/s²), żeby robot ruszał i zatrzymywał się łagodnie, i ograniczenie PWM, żeby nie zasilać silników pełną mocą przy pierwszych próbach.

### 4.3.4 Warstwa bezpieczeństwa

Szkielet maszyny stanów (pseudokod):

```cpp
enum State { OK, SLOW, BLOCK_FWD, STOPPED_LATCH };

void safety_step() {
  bool bump   = any_bumper_pressed();
  float front = min(tof[0], tof[1], tof[2], tof[3]);
  bool stale  = (millis() - last_cmd_ms) > 300;         // brak komend
  bool low    = vbat_per_cell < 3.4f;                    // bateria
  bool fault  = digitalRead(FLT_PIN) == LOW;             // błąd sterownika

  if (bump || fault || low) state = STOPPED_LATCH;       // zatrzask
  else if (stale)           cmd = 0;                     // zatrzymaj, bez zatrzasku
  else if (front < 0.15f)   state = BLOCK_FWD;           // blokuj jazdę do przodu
  else if (front < 0.30f)   state = SLOW;                // 50 % prędkości
  else                      state = OK;

  apply_state_to_command();   // BLOCK_FWD: v = min(v, 0); STOPPED_LATCH: v = 0, ω = 0
}
```

Zasady:

- `STOPPED_LATCH` kasuje się dopiero na wyraźną komendę (np. przycisk na padzie) po usunięciu przyczyny.
- Przy `BLOCK_FWD` wolno cofać i obracać się w miejscu, więc robot może wyjechać z pułapki.
- Prędkość jest zawsze ograniczona (początkowo 0,2 m/s, potem do 0,3 m/s).
- Przy utracie komunikacji z Pi (brak komend 300 ms) robot zatrzymuje się sam.
- Zadziałanie sterownika G2 (FLT) wyłącza silniki (SLP w stan niski).

### 4.3.5 Tematy micro-ROS

| Temat | Typ | Kierunek | Częstotliwość |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | do ESP32 | do 20 Hz |
| `/wheel/odom` | `nav_msgs/Odometry` | z ESP32 | 50 Hz |
| `/imu/data` | `sensor_msgs/Imu` | z ESP32 | 50 Hz |
| `/tof/front_left`, `/tof/front_right`, `/tof/left`, `/tof/right` | `sensor_msgs/Range` | z ESP32 | 20 Hz |
| `/bumpers` | `std_msgs/UInt8` (maska bitowa) | z ESP32 | zdarzenia + 5 Hz |
| `/battery` | `sensor_msgs/BatteryState` | z ESP32 | 1 Hz |
| `/safety/state` | `std_msgs/String` lub `UInt8` | z ESP32 | zdarzenia + 2 Hz |
| `/safety/reset` | `std_msgs/Empty` | do ESP32 | zdarzenia |

Synchronizacja czasu: biblioteka micro-ROS pozwala zsynchronizować zegar ESP32 z agentem (funkcja `rmw_uros_sync_session`). Bez tego znaczniki czasu z ESP32 mogą być przesunięte względem reszty systemu, co psuje fuzję danych i nagrania.

### 4.3.6 Piny

Dokładna tabela połączeń jest w Dodatku A. Przestrzegaj zasady: nie używaj pinów 0, 3, 45, 46 (rozruchowe), 19–20 (USB), 26–37 (pamięć flash i PSRAM w wersji N8R8), 48 (dioda RGB w niektórych wersjach).

## 4.4 Pakiet ROS2 robota

Utwórz obszar roboczy `~/ros2_ws` i w nim pakiet `robot_bringup`. W pakiecie:

```
robot_bringup/
  urdf/robot.urdf.xacro        (geometria i ramki)
  config/ekf.yaml              (fuzja odometrii i IMU)
  config/twist_mux.yaml        (priorytety sterowania)
  config/joy_teleop.yaml       (ustawienia pada)
  config/slam_toolbox.yaml     (mapowanie)
  launch/bringup.launch.py     (cała podstawowa konfiguracja)
```

**Ramki (URDF):** `base_footprint` (rzut na podłogę), `base_link`, `laser` (lidar), `imu_link`, `tof_*` (4 czujniki), `bumper_*` (opcjonalnie). Pozycje zmierz miarką od środka osi kół i wpisz do URDF. Błąd położenia lidara o kilka centymetrów jest nieszkodliwy, ale błędny kierunek (obrót o 180°) psuje mapę, więc sprawdź orientację w RViz.

**Parametry:** promień koła 0,045 m, rozstaw kół `b` (zmierz między środkami kół dotykających podłogi), impulsy na obrót koła (domyślnie 9600).

**Uruchamianie:** `bringup.launch.py` startuje:

1. `micro_ros_agent serial --dev /dev/esp32`,
2. sterownik lidara (`ldlidar_stl_ros2`, port `/dev/ldlidar`, ramka `laser`),
3. `robot_state_publisher`,
4. `ekf_node` (`robot_localization`): łączy `/wheel/odom` i `/imu/data`, publikuje `odom → base_footprint`,
5. `joy_node` i `teleop_twist_joy`,
6. `twist_mux`.

## 4.5 Teleoperacja gamepadem

Konfiguracja `teleop_twist_joy`:

- **Przycisk zezwolenia (dead-man):** robot jedzie tylko wtedy, gdy trzymasz przycisk (np. LB). Puszczenie zatrzymuje robota.
- Lewy drążek pionowo: prędkość liniowa. Prawy drążek poziomo: skręt.
- Skale początkowe: do 0,2 m/s liniowo i 1,0 rad/s kątowo.
- Martwa strefa drążków ustawiona w `joy_node` (parametr `deadzone`, typowo 0,05–0,1).
- Dodatkowe przyciski: start/stop nagrania (rozdział 5), reset zatrzasku bezpieczeństwa, oznaczenie złej próbki.

`twist_mux` łączy źródła z priorytetami: **1.** zatrzymanie awaryjne, **2.** pad, **3.** sieć neuronowa, **4.** nawigacja Nav2 (opcjonalnie). Pad zawsze wygrywa z siecią.

Test: sprawdź `ros2 topic echo /cmd_vel` przy poruszaniu drążkami. Wartości mają zmieniać się płynnie od −1 do 1 przemnożone przez skalę.

## 4.6 Kalibracja

Wykonaj na podłodze, na płaskiej powierzchni, prędkością 0,15–0,2 m/s.

1. **Skala odległości (promień koła).** Przejedź prosto około 2 m (zaznacz taśmą start i metę). Porównaj odległość z odometrii z odległością zmierzoną miarką. Skoryguj promień: `r_nowy = r · (zmierzona / z_odometrii)`.
2. **Rozstaw kół.** Obróć robota w miejscu o 360° (zaznacz kierunek początkowy). Jeśli obrót z odometrii jest zbyt duży lub mały, popraw `b`: `b_nowy = b · (z_odometrii / rzeczywisty)`. Powtórz kilka razy i uśrednij.
3. **Dryf do boku przy jeździe prosto.** Jeśli robot ucieka na jedną stronę, popraw proporcję kół (różnica promieni lub współczynników wyprzedzenia). Często winny jest luz w kółku podporowym lub różna siła silników.
4. **IMU.** Kalibracja żyroskopu przy postoju i magnetometru (BNO085 robi to w tle, ale pomaga ruch „ósemką" kilka sekund). Sprawdź w RViz, czy kąt z IMU i z odometrii zgadzają się po obrocie o 360°.
5. **Lidar.** Ustaw robota przy prostej ścianie. W RViz ściana ma być prostą linią prostopadłą do przodu robota. Jeśli jest przesunięta, popraw kąt `laser` w URDF.
6. **ToF.** Postaw płaską przeszkodę 10, 20, 30 cm przed każdym czujnikiem. Odczyt powinien zgadzać się z miarką w granicach kilku centymetrów. Zapisz poprawkę (offset) dla każdego.

> **Kontrola:** po przejechaniu pokoju i powrocie do punktu startu odometria (z IMU) pokazuje błąd pozycji rzędu kilku centymetrów na kilka metrów, a mapa z SLAM jest czysta, bez „podwojonych" ścian.

## 4.7 Mapowanie i lokalizacja (SLAM)

1. Uruchom `slam_toolbox` w trybie mapowania online (`online_async`) z danymi z lidara i odometrii z EKF.
2. Na komputerze uruchom RViz, pokaż `/map` i `/scan`.
3. Jedź padem **bardzo wolno** (0,1–0,15 m/s), obwodem pokoju i potem po środku. Unikaj gwałtownych obrotów, bo SLAM traci orientację.
4. Wracaj do początku, żeby domknąć pętlę. Mapa powinna się „zaskoczyć".
5. Zapisz mapę (serializacja `slam_toolbox` i plik obrazu `map_saver`), zrób kopię.
6. Przełącz na tryb lokalizacji na zapisanej mapie. Pozycja z lokalizacji może być wejściem sieci w etapie B treningu.

Nav2 (planowanie i omijanie przeszkód) jest opcjonalny. Może posłużyć do generowania **danych referencyjnych** (np. porównanie trajektorii z trajektorią nawigacji klasycznej) i jako bezpieczna alternatywa.

## 4.8 Testy bezpieczeństwa (obowiązkowe przed rozdziałem 5)

Każdy test zrób na podłodze, na wolnej przestrzeni, z palcem na wyłączniku.

| Test | Jak | Wynik oczekiwany |
|---|---|---|
| Wyłącznik główny | W trakcie jazdy wyłącz | Natychmiastowe zatrzymanie |
| Dead-man na padzie | Puść przycisk w trakcie jazdy | Zatrzymanie w ułamku sekundy |
| Utrata komend | Zabij `teleop` / odłącz Wi-Fi | Zatrzymanie w ciągu ok. 0,3 s |
| Utrata Pi | Odłącz kabel USB do ESP32 | Zatrzymanie |
| ToF < 15 cm | Podjedź do ściany | Zatrzymanie, cofanie dozwolone |
| ToF < 30 cm | Podjedź do ściany | Spowolnienie |
| Zderzak | Naciśnij zderzak (każdy z 4 styków) | Zatrzymanie i zatrzask |
| Niskie napięcie | Zasil z zasilacza i obniż napięcie do progu | Zatrzymanie |
| Reset zatrzasku | Naciśnij przycisk | Powrót do działania |
| Restart ESP32 | Reset przyciskiem | Robot się nie rusza bez komendy |

> **Kontrola:** wszystkie testy zaliczone. Jeśli któryś nie przechodzi, nie przechodź do jazdy autonomicznej.
\newpage

# 5. Trenowanie sieci

## 5.1 Co chcemy osiągnąć i w jakiej kolejności

Uczenie z naśladowania (behavior cloning): sieć dostaje to, co widzi robot, i uczy się wyjścia, które w tej sytuacji wybrałby człowiek na padzie. Nie wystarczy jednak nagrać kilka jazd i oczekiwać, że robot „zrozumie instrukcję". Dlatego idziemy trzema etapami, każdy daje działający wynik:

| Etap | Co robot potrafi | Wejście sieci | Szacowany nakład danych |
|---|---|---|---|
| **A. Jazda reaktywna** | Jedzie przed siebie i omija przeszkody | Skan lidara, ToF, IMU | około 1–2 godziny jazdy |
| **B. Cel z numerem** | Jedzie do wybranego pokoju („cel 1 = kuchnia") | A + pozycja z lokalizacji + identyfikator celu | kilkadziesiąt przejazdów na cel |
| **C. Instrukcja tekstowa** | Rozumie krótkie polecenia | B + wektor zdania z małego modelu językowego | zależy od liczby sformułowań |

Liczby są **orientacyjne**. Potrzebna liczba demonstracji zależy od mieszkania, jakości danych i od tego, jak zróżnicowane są sytuacje. Zacznij od etapu A: jest prosty i od razu pokazuje, czy cały łańcuch (dane → trening → wdrożenie) działa.

**Czego może nie zauważyłeś.** Robot ma tylko lidar 2D. W wielu pokojach różne miejsca wyglądają podobnie dla lidara (np. korytarz i prosty odcinek ściany), więc sieć sama z lidara nie wie, gdzie jest. Dlatego etap B korzysta z **pozycji na mapie** z lokalizacji (rozdział 4.7): to znacznie ułatwia uczenie celów. Kamera (patrz 7.5) zwiększyłaby możliwości, ale jest poza obecnym zakresem.

## 5.2 Komputer do treningu

Model z tej książki jest **mały** (od kilkudziesięciu tysięcy do około miliona parametrów). Takie sieci uczą się na procesorze komputera w minuty lub kwadrans, więc **do etapu A i B wystarczy Twój komputer z i5 i 16 GB RAM**. RunPod (GPU w chmurze) przyda się, jeśli:

- dodasz kamerę i sieć obrazową,
- zrobisz dużo eksperymentów (przeszukiwanie hiperparametrów),
- użyjesz większego modelu do etapu C.

Dzięki temu nie musisz od razu płacić za GPU. Rozdział 5.7 opisuje, jak używać RunPod, gdy będzie potrzebny.

## 5.3 Zbieranie danych

### Zasady sesji nagrywania

1. **Robot z pełnym zabezpieczeniem** (rozdział 4.8 zaliczone). Prędkość maksymalna 0,2 m/s lub nieco większa.
2. **Stała konfiguracja robota** podczas całej serii nagrań: te same czujniki, te same pozycje, ta sama kalibracja. Jeśli coś zmieniasz (np. ToF), to zaczynasz nową serię danych.
3. **Różnorodność:** różne punkty startu, różny układ mebli i przedmiotów na podłodze, różne pory dnia (światło nie wpływa na lidar, ale ludzie i drzwi tak), otwarte i zamknięte drzwi.
4. **Odzyskiwanie:** nagrywaj też sytuacje, w których robot zbliżył się za blisko ściany i człowiek go wyprowadza. Sieć uczy się wtedy, jak wracać do dobrej trajektorii. Same idealne jazdy zawodzą po pierwszym błędzie.
5. **Jakość prowadzenia:** jedź płynnie i konsekwentnie. Jeśli kilka razy skręcasz w lewo i w prawo bez powodu, sieć nauczy się chaosu. Jeśli zrobiłeś zły przejazd, oznacz go przyciskiem „zła próbka" i odrzuć później.
6. **Etykiety:** przed każdym przejazdem ustaw cel (etap B) przyciskami lub poleceniem. Zapisz go w metadanych.

### Przepływ nagrywania

- Przycisk „start/stop" na padzie uruchamia i zatrzymuje nagrywanie (`ros2 bag record` z kontrolującym węzłem lub skrypt).
- Nagrywaj tematy: `/scan`, `/tof/*`, `/imu/data`, `/wheel/odom`, `/cmd_vel` (to jest „akcja człowieka"), `/bumpers`, `/safety/state`, `/battery`, `/tf`, `/map` (jeśli lokalizacja działa) oraz tematy etykiet.
- Format: `rosbag2` w formacie MCAP (kompresja, szybki odczyt).
- Każdy przejazd to osobny plik. Nazwa zawiera datę, godzinę i cel.
- Metadane w pliku JSON obok: data, cel, wersja firmware, wersja kalibracji, napięcie akumulatora na starcie, uwagi.

### Rozmiar danych

Skan lidara 10 Hz ≈ kilkaset punktów, pozostałe tematy lekkie. Godzina nagrania to rzędu setek megabajtów po kompresji. Nie planuj więc osobnego dysku, ale rób kopie zapasowe.

## 5.4 Przygotowanie zbioru danych

Skrypt konwertujący (Python) wykonuje:

1. Odczyt przejazdów z `rosbag2`.
2. **Synchronizacja** na stałą częstotliwość, np. 10 Hz: dla każdej chwili bierze najbliższą próbkę każdego czujnika. Pomiń początek i koniec każdego przejazdu (rozruch i hamowanie).
3. **Wejście (obserwacja):**
   - skan lidara sprowadzony do 72 przedziałów co 5° (minimum z przedziału, ograniczone do 3 m i przeskalowane do 0–1),
   - 4 odczyty ToF (ograniczone do 1,3 m, przeskalowane),
   - prędkość kątowa z IMU i prędkość liniowa z odometrii,
   - poprzednia akcja (zmniejsza „drżenie" sieci),
   - dla etapu B: pozycja (x, y, cos θ, sin θ) i identyfikator celu (kodowanie one-hot).
4. **Wyjście (akcja):** prędkość liniowa i kątowa z `/cmd_vel` człowieka, znormalizowane do zakresu −1…1.
5. **Filtrowanie:** odrzucenie próbek oznaczonych „zła próbka", fragmentów bez ruchu i fragmentów po zadziałaniu zabezpieczenia.
6. **Podział:** na zbiory treningowy, walidacyjny i testowy **według przejazdów** (całe przejazdy do jednego zbioru), nie według pojedynczych klatek. Inaczej walidacja jest zbyt optymistyczna, bo sąsiednie klatki są niemal identyczne.
7. Zapis w formacie `numpy` lub Parquet.

## 5.5 Model

**Etap A i B:** mała sieć w PyTorch.

- Wejście: wektor ok. 80–90 liczb (lidar + ToF + IMU + odometria + poprzednia akcja; w etapie B dodatkowo pozycja i cel).
- Architektura: kilka warstw w pełni połączonych (np. 256 → 256 → 128, aktywacja ReLU lub GELU, normalizacja warstwowa) albo mały filtr 1D nad skanem lidara i warstwy w pełni połączone dla reszty.
- Wyjście: 2 liczby (prędkość liniowa i kątowa) przez `tanh`.
- Funkcja straty: błąd średniokwadratowy lub Huber (odporniejszy na odstępstwa).
- Opcjonalnie krótka pamięć: kilka ostatnich klatek lub mała sieć GRU. Zacznij bez, dodawaj, jeśli robot „zapomina".

**Augmentacja:**

- lustrzane odbicie skanu i ToF razem ze zmianą znaku prędkości kątowej (podwaja dane, jeśli wnętrze jest symetryczne; w etapie B z pozycją nie używaj),
- dodanie niewielkiego szumu do skanu,
- losowe wygaszanie wybranych kierunków (symulacja brakujących odczytów).

**Etap C (opcjonalny):** instrukcję zamienia na wektor mały model zdaniowy (np. kompaktowy model embeddingów zdań, uruchamiany **na komputerze**, nie na Pi, a zakodowana instrukcja przesyłana jako wektor). Rozważ zaczynanie od zbioru kilku zdefiniowanych instrukcji i dopiero potem rozszerzanie.

## 5.6 Trening i ocena

1. Środowisko: Python 3.10+ z PyTorch na komputerze. Uruchom trening na procesorze. Zacznij od małej liczby epok i sprawdź, czy strata spada.
2. Obserwuj stratę treningową i walidacyjną. Jeśli walidacyjna rośnie, a treningowa spada, sieć się przeucza: dodaj dane, augmentację lub zmniejsz sieć.
3. **Błąd na zbiorze testowym nie wystarcza.** Naśladowanie ma znany problem: sieć dobrze odtwarza ruchy na nagranych trajektoriach, ale w prawdziwej jeździe jej błędy kumulują się i robot trafia w sytuacje, których w danych nie było. Dlatego najważniejszą miarą jest **jazda w prawdziwym pokoju**.
4. **Protokół oceny jazdą:** zestaw 10–20 przejazdów w stałych warunkach z różnych punktów startu. Zapisuj: ukończone / zderzenie / utknięcie, czas, liczbę interwencji człowieka. Porównuj kolejne wersje modelu tą samą miarą.
5. **Iteracja (DAgger w uproszczeniu):** gdy robot jedzie sam i zaczyna błądzić, przejmij sterowanie padem i go wyprowadź. Zapisz ten fragment jako nowe dane z „korektą". Dodawanie takich korekt jest bardzo skuteczne, bo pokazuje sieci sytuacje, w których sama sobie szkodzi.
6. **Wersjonowanie:** każdy model w folderze `modele/` z nazwą zawierającą datę i opis danych oraz plik z wynikami oceny.

## 5.7 Trening na RunPod (gdy będzie potrzebny)

1. Załóż konto, doładuj saldo (niewielka kwota wystarczy na początek).
2. Utwórz pod z szablonem PyTorch. Wybierz tanie GPU. Dodaj wolumin sieciowy, jeśli chcesz zachować dane między sesjami.
3. Prześlij dane (np. `rsync`/`scp` przez SSH lub `runpodctl`). Wysyłaj spakowany, skonwertowany zbiór (z 5.4), nie surowe nagrania.
4. Uruchom trening w `tmux`, żeby przerwanie połączenia nie zabiło procesu.
5. Pobierz wytrenowany model (plik wag i plik ONNX) oraz logi.
6. **Zatrzymaj lub usuń pod zaraz po zakończeniu.** Płacisz za czas działania, także gdy nic nie liczy.

# 6. Wgrywanie i uruchamianie sieci

## 6.1 Eksport modelu

1. W PyTorch ustaw model w tryb `eval()`.
2. Wyeksportuj do ONNX (`torch.onnx.export`) z jednym wejściem i jednym wyjściem o stałych rozmiarach.
3. Sprawdź na komputerze, że wynik ONNX (ONNX Runtime) zgadza się z wynikiem PyTorch na kilku próbkach (różnica rzędu 1e-5).
4. Zapisz razem z modelem plik z **parametrami normalizacji** (średnie, skale, kolejność wejść) i listą celów. Bez nich nie da się uruchomić modelu poprawnie.

## 6.2 Wgranie na Pi i pomiar szybkości

1. Skopiuj model i plik normalizacji na Pi (`scp`).
2. Zainstaluj ONNX Runtime w środowisku Python (`pip install onnxruntime`; na Pi 5 w architekturze aarch64 dostępne są gotowe pakiety, **do sprawdzenia**).
3. Zmierz czas przetworzenia jednej próbki. Dla tak małego modelu powinien wynosić ułamki milisekundy do kilku milisekund. Jeśli jest dłuższy niż 20 ms, coś jest nie tak (zbyt duży model lub kopiowanie danych).

## 6.3 Węzeł `policy_node`

Węzeł ROS2 w Pythonie:

1. Subskrybuje `/scan`, `/tof/*`, `/imu/data`, `/wheel/odom`, ewentualnie pozycję i cel (etap B).
2. Co 100 ms (10 Hz) buduje wektor wejściowy **tak samo jak w 5.4** (ta sama kolejność, ten sam przedział, ta sama normalizacja). Najczęstsza przyczyna dziwnego zachowania to niezgodność tego przygotowania z treningowym.
3. Uruchamia model, mnoży wyjście przez skalę prędkości.
4. Ogranicza wyjście: maksymalna prędkość (początkowo 0,2 m/s), maksymalne przyspieszenie.
5. Publikuje na `/cmd_vel_policy`. `twist_mux` przekazuje ten temat dalej tylko wtedy, gdy nie ma wyższego priorytetu i gdy włączysz tryb autonomiczny.
6. Gdy dane wejściowe są nieaktualne (np. brak skanu od 300 ms), publikuje zero.

**Włączanie autonomii:** dedykowany przycisk na padzie (przełącznik „autonomia wł./wył."), z przyciskiem dead-man. Puszczenie lub wciśnięcie pada przejmuje sterowanie. Domyślnie po starcie autonomia jest **wyłączona**.

## 6.4 Pierwsze próby autonomiczne

1. Wybierz pokój z małą liczbą przedmiotów, usuń kable z podłogi, zabierz lekkie rzeczy, które mogą się zaplątać w koła.
2. Zdejmij z podłogi wszystko, co kończy się na wysokości ToF poniżej 4 cm.
3. Prędkość maksymalna 0,15–0,2 m/s.
4. Zacznij od etapu A: robot ma jechać do przodu i omijać ściany. Obserwuj z ręką na wyłączniku lub z padem w ręce.
5. Notuj każdą interwencję: kiedy, gdzie, dlaczego. Z notatek robisz plan kolejnych nagrań (5.6, punkt 5).
6. Dopiero gdy etap A działa bez zderzeń w 10 przejazdach, przechodź do B.

## 6.5 Uruchamianie automatyczne (usługi systemowe)

Gdy wszystko działa, skonfiguruj usługi `systemd`:

- usługa `robot-bringup` uruchamia agenta micro-ROS, lidar, EKF, teleoperację, `twist_mux` po starcie systemu,
- usługa `robot-policy` uruchamia `policy_node` (autonomia domyślnie wyłączona),
- usługi restartują się po awarii.

Po restarcie Pi robot powinien być gotowy do teleoperacji bez ręcznego uruchamiania czegokolwiek, ale nigdy nie rusza sam.

## 6.6 Wersjonowanie i cofanie zmian

- Każda wersja modelu ma numer. Pi trzyma poprzednią wersję obok nowej.
- Jeśli nowy model jedzie gorzej, wracasz do poprzedniego jednym poleceniem (zmiana dowiązania lub parametru).
- Dodawanie danych zawsze tworzy nową wersję. Nie nadpisuj starych danych ani modeli.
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
