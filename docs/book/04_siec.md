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
