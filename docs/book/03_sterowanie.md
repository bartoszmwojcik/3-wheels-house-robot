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
