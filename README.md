# Reproducing data in "Adaptive Jamming Mitigation for Clustered Energy-Efficient LoRa-BLE Hybrid Wireless Sensor Networks" with a random number generator

**Summary**

- The article's only supplementary file holds 18 text files of 207 values each: energy consumption, retransmissions and resilience (recovery time) for BLE, LoRa and BLE-LoRa networks, without ("simple") and with ("mit") the mitigation algorithm. 3,622 of the 3,726 values equal output of MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489): `a + b * rand` printed to 4 decimals, or integers `lo - 1 + ceil(k * rand)`.
- Each file is 207 consecutive draws of one stream, and the files follow each other in it (energy, retransmissions, resilience for each network). Energy-BLE-simple begins 0.8147, 0.9058, 0.127, the first three `rand` values of a fresh MATLAB session.
- The paper presents the values as measurements from "experimental tests" on a university campus and says the data "are contained within the article and Supplementary Materials". It does not say they were simulated or generated.
- The other 104 values differ from the generated value, 77 of them in a single digit (for example 0.1915 printed as 0.2915). The published figures plot the files as published: all 2,034 measurable bars of Figs. 2, 4, 5, 7, 8 and 10 equal the file values, including the 70 cells that do not reproduce, and the tallest values in Figs. 11 and 12 are cells that do not reproduce.
- Four of the paper's six retransmission statistics are recomputed exactly from the files, e.g. Levene's p = 0.54121 for BLE and rank-sum p = 0.00040 for BLE-LoRa.

## Paper

Carolina Del-Valle-Soto, Leonardo J. Valdivia, Ramiro Velázquez, José A. Del-Puerto-Flores, José Varela-Aldás, Paolo Visconti. "Adaptive Jamming Mitigation for Clustered Energy-Efficient LoRa-BLE Hybrid Wireless Sensor Networks". *Sensors* 25(6), 1931 (2025). DOI: [10.3390/s25061931](https://doi.org/10.3390/s25061931). Europe PMC: [PMC11946738](https://europepmc.org/article/PMC/PMC11946738).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The article's supplementary file `sensors-25-01931-s001.zip` ([MDPI](https://www.mdpi.com/article/10.3390/s25061931/s1), or the PMC copy at `https://pmc-oa-opendata.s3.amazonaws.com/PMC11946738.1/sensors-25-01931-s001.zip`) contains a folder `Datav2/` with 18 text files, for example `Energy-BLE-simple.txt`. Each file is one column of 207 numbers, one per line. `datav2_supplement.csv` in this repository is a transcription of all 18 files (column = file name, `row` = line number), so you can check it against the originals; `transcribe_supplement.py` made it.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Sensors-2025-PMC11946738-10.3390--s25061931-jamming-energy-recovery-times.git
   cd Sensors-2025-PMC11946738-10.3390--s25061931-jamming-energy-recovery-times
   ```
3. **Install.** Python 3 and:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState(5489).random_sample()`, which gives the same doubles as MATLAB's `rand` after `rng('default')`; that stream has not changed between NumPy versions. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   file                                    stream  recipe                       reproduced
   Energy-BLE-simple                      0-206    0 + 1 * u                    204 of 207
   Energy-BLE-Lora-mit                    0-206    0 + 0.2 * u                  192 of 207
   Retransmissions-BLE-Lora-mit         207-413    2 + ceil(3 * u)              207 of 207
   Resilience-BLE-Lora-mit              414-620    4 + 4 * u                    207 of 207
   Retransmissions-BLE-simple           639-845    0 + ceil(8 * u)              207 of 207
   Resilience-BLE-simple                846-1052   3.5 + 8.5 * u                207 of 207
   Energy-Lora-simple                  1881-2087   0 + 1.1 * u                  195 of 207
   Retransmissions-Lora-simple         2088-2294   2 + ceil(8 * u)              205 of 207
   Resilience-Lora-simple              2295-2501   4 + 12 * u                   205 of 207
   Energy-BLE-Lora-simple              3123-3329   0 + 0.5 * u                  187 of 207
   Retransmissions-BLE-Lora-simple     3330-3536   1 + ceil(6 * u)              205 of 207
   Resilience-BLE-Lora-simple          3537-3743   4 + 5 * u                    200 of 207
   Energy-BLE-mit                      3744-3950   0 + 0.3 * u                  193 of 207
   Retransmissions-BLE-mit             3951-4157   1 + ceil(8 * u)              205 of 207
   Resilience-BLE-mit                  4158-4364   5 + 5 * u                    204 of 207
   Energy-Lora-mit                     4365-4571   0 + 0.3 * u                  195 of 207
   Retransmissions-Lora-mit            4572-4778   2 + ceil(6 * u)              202 of 207
   Resilience-Lora-mit                 4779-4985   5 + 7 * u                    202 of 207

   104 of 3726 published values differ from the generated value (listed in not_reproduced.csv; expected 104).
   3622 of 3622 claimed values reproduced (3726 values in 18 files examined).
   ```
   Success is the last line `3622 of 3622 claimed values reproduced` and exit status 0. It writes `compare.csv` (published, generated and diff for every reproduced cell) and `not_reproduced.csv` (the 104 other cells).
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(5000)   # MATLAB: rng('default'); u = rand(5000, 1)
   print([round(float(x), 4) for x in u[0:3]])            # Energy-BLE-simple, rows 1-3
   print([round(float(4 + 4 * x), 4) for x in u[414:417]])  # Resilience-BLE-Lora-mit, rows 1-3
   print([int(np.ceil(8 * x)) for x in u[639:642]])       # Retransmissions-BLE-simple, rows 1-3
   ```
   prints
   ```
   [0.8147, 0.9058, 0.127]
   [6.8734, 7.8746, 6.1253]
   [2, 5, 6]
   ```
   These are lines 1-3 of `Datav2/Energy-BLE-simple.txt` (0.8147, 0.9058, 0.127), of `Datav2/Resilience-BLE-Lora-mit.txt` (6.8734, 7.8746, 6.1253) and of `Datav2/Retransmissions-BLE-simple.txt` (2, 5, 6).
6. **The other language.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) ends with `3622 of 3622 claimed values reproduced in MATLAB/Octave (3726 values in 18 files examined).`

## Dataset

The supplementary zip (`sensors-25-01931-s001.zip`, folder `Datav2/`) is the only data file of the article. Its 18 files are named `<metric>-<network>-<simple|mit>.txt`; the figure axis labels ("Energy simple BLE (J)", "Energy BLE with mitigation (J)", "Resilience (s) simple BLE") tie "simple" to the network without mitigation and "mit" to the network with it. What the paper says:

- Data Availability Statement: "Data are contained within the article and Supplementary Materials."
- Section 3.1: "Experimental tests were conducted in both indoor and outdoor environments within a university campus, where interference sources such as Wi-Fi networks and mobile devices affected BLE, while long-range interference from other LoRa networks was simulated."
- Section 4.1: "In the first phase, sensor nodes operate exclusively in BLE mode without any mitigation strategies. Energy consumption data are collected every hour over 24 h to establish a baseline measurement of power usage under normal network conditions."
- Section 3.5: "We made a MATLAB R2024b script that performs a statistical validation of energy consumption reductions before and after the implementation of a mitigation strategy across three different network configurations: BLE, LoRa, and BLE-LoRa hybrid."
- Section 4.5: "Figure 12 was constructed based on experimental data collected from real-world jamming scenarios in a heterogeneous LoRa-BLE wireless sensor network."
- Figure 2 caption: "Impact of the proposed mitigation algorithm on BLE energy consumption under jamming conditions." (Figs. 3-10 have the same form for retransmissions, resilience, LoRa and LoRa and BLE.)

The words "simulated" and "simulation" in the article refer to the interference ("long-range interference from other LoRa networks was simulated"; "real-time simulation of jamming scenarios", Section 3). The Methods, captions and data statement do not mention random numbers, a seed, or generated energy, retransmission or recovery-time values.

## Finding

```matlab
% Every claimed value of the 18 supplementary files (sensors-25-01931-s001.zip, folder Datav2/).
% Each file is 207 consecutive draws of one MATLAB stream, in this order.
rng('default');          % MATLAB's default stream: Mersenne Twister, seed 5489
u = rand(4986, 1);       % u(k) is stream position k-1

% Positions 0-206: two files use the same first 207 draws
Energy_BLE_simple = round(u(1:207) * 1e4) / 1e4;                      % 0 to 1 J
Energy_BLE_Lora_mit = round(0.2 * u(1:207) * 1e4) / 1e4;              % 0 to 0.2 J

% Positions 207-620: BLE-LoRa with mitigation, continued
Retransmissions_BLE_Lora_mit = 2 + ceil(3 * u(208:414));              % integers 3 to 5
Resilience_BLE_Lora_mit = round((4 + 4 * u(415:621)) * 1e4) / 1e4;    % 4 to 8 s

% Positions 621-638 are not used by any file.
% Positions 639-1052: BLE without mitigation
Retransmissions_BLE_simple = ceil(8 * u(640:846));                    % integers 1 to 8
Resilience_BLE_simple = round((3.5 + 8.5 * u(847:1053)) * 1e4) / 1e4; % 3.5 to 12 s

% Positions 1053-1880 are not used by any file.
% Positions 1881-2501: LoRa without mitigation
Energy_Lora_simple = round(1.1 * u(1882:2088) * 1e4) / 1e4;           % 0 to 1.1 J
Retransmissions_Lora_simple = 2 + ceil(8 * u(2089:2295));             % integers 3 to 10
Resilience_Lora_simple = round((4 + 12 * u(2296:2502)) * 1e4) / 1e4;  % 4 to 16 s

% Positions 2502-3122 are not used by any file.
% Positions 3123-3743: BLE-LoRa without mitigation
Energy_BLE_Lora_simple = round(0.5 * u(3124:3330) * 1e4) / 1e4;       % 0 to 0.5 J
Retransmissions_BLE_Lora_simple = 1 + ceil(6 * u(3331:3537));         % integers 2 to 7
Resilience_BLE_Lora_simple = round((4 + 5 * u(3538:3744)) * 1e4) / 1e4;  % 4 to 9 s

% Positions 3744-4364: BLE with mitigation
Energy_BLE_mit = round(0.3 * u(3745:3951) * 1e4) / 1e4;               % 0 to 0.3 J
Retransmissions_BLE_mit = 1 + ceil(8 * u(3952:4158));                 % integers 2 to 9
Resilience_BLE_mit = round((5 + 5 * u(4159:4365)) * 1e4) / 1e4;       % 5 to 10 s

% Positions 4365-4985: LoRa with mitigation
Energy_Lora_mit = round(0.3 * u(4366:4572) * 1e4) / 1e4;              % 0 to 0.3 J
Retransmissions_Lora_mit = 2 + ceil(6 * u(4573:4779));                % integers 3 to 8
Resilience_Lora_mit = round((5 + 7 * u(4780:4986)) * 1e4) / 1e4;      % 5 to 12 s
```

- **Distributions.** Energy files are `b * rand` with b = 1, 1.1, 0.5 (without mitigation) and 0.3, 0.3, 0.2 (with mitigation); resilience files are `a + b * rand` (3.5 + 8.5, 5 + 5, 4 + 12, 5 + 7, 4 + 5, 4 + 4 seconds); retransmission files are integers spread evenly over 1-8, 2-9, 3-10, 3-8, 2-7 and 3-5. The reproduced cells fit a flat spread over each range (chi-square p 0.21 to 0.93, check 1).
- **Stream positions.** All 18 files start at a multiple of 207 (one file) in the same stream, plus 18 for every file after position 621 (check 2). For each network the energy, retransmission and resilience files are consecutive blocks. Energy-BLE-simple and Energy-BLE-Lora-mit use the same draws 0-206. Draws 621-638, 1053-1880 and 2502-3122 appear in no file.
- **Derived values.** None: every claimed cell is one draw, scaled and rounded to 4 decimals (or to an integer).
- The paper does not say these values were simulated or generated.

See "How to reproduce" for running and checking it.

## Published vs generated values

Generated values are rounded as printed; `*` marks a cell that does not reproduce. Rows 1-3 and the last row of every file, in stream order. All cells: `compare.csv` (3,622 reproduced) and `not_reproduced.csv` (104).

<table>
<tr><th rowspan="2">file (.txt)</th><th rowspan="2">stream positions</th><th colspan="2">row 1</th><th colspan="2">row 2</th><th colspan="2">row 3</th><th colspan="2">row 207</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Energy-BLE-simple</td><td>0-206</td><td>0.8147</td><td>0.8147</td><td>0.9058</td><td>0.9058</td><td>0.127</td><td>0.127</td><td>0.8759</td><td>0.8759</td></tr>
<tr><td>Energy-BLE-Lora-mit</td><td>0-206</td><td>0.1629</td><td>0.1629</td><td>0.1812</td><td>0.1812</td><td>0.0254</td><td>0.0254</td><td>0.1752</td><td>0.1752</td></tr>
<tr><td>Retransmissions-BLE-Lora-mit</td><td>207-413</td><td>4</td><td>4</td><td>4</td><td>4</td><td>4</td><td>4</td><td>5</td><td>5</td></tr>
<tr><td>Resilience-BLE-Lora-mit</td><td>414-620</td><td>6.8734</td><td>6.8734</td><td>7.8746</td><td>7.8746</td><td>6.1253</td><td>6.1253</td><td>6.9546</td><td>6.9546</td></tr>
<tr><td>Retransmissions-BLE-simple</td><td>639-845</td><td>2</td><td>2</td><td>5</td><td>5</td><td>6</td><td>6</td><td>4</td><td>4</td></tr>
<tr><td>Resilience-BLE-simple</td><td>846-1052</td><td>9.4054</td><td>9.4054</td><td>9.9438</td><td>9.9438</td><td>7.1775</td><td>7.1775</td><td>11.4849</td><td>11.4849</td></tr>
<tr><td>Energy-Lora-simple</td><td>1881-2087</td><td>0.4482</td><td>0.4482</td><td>0.9725</td><td>0.9725</td><td>0.6029</td><td>0.6029</td><td>0.6716*</td><td>0.3716</td></tr>
<tr><td>Retransmissions-Lora-simple</td><td>2088-2294</td><td>9</td><td>9</td><td>10</td><td>10</td><td>4</td><td>4</td><td>5*</td><td>3</td></tr>
<tr><td>Resilience-Lora-simple</td><td>2295-2501</td><td>5.6321</td><td>5.6321</td><td>13.4667</td><td>13.4667</td><td>5.1088</td><td>5.1088</td><td>12.0496</td><td>12.0496</td></tr>
<tr><td>Energy-BLE-Lora-simple</td><td>3123-3329</td><td>0.4882</td><td>0.4882</td><td>0.2966</td><td>0.2966</td><td>0.1522</td><td>0.1522</td><td>0.3543</td><td>0.3543</td></tr>
<tr><td>Retransmissions-BLE-Lora-simple</td><td>3330-3536</td><td>3</td><td>3</td><td>4</td><td>4</td><td>3</td><td>3</td><td>5</td><td>5</td></tr>
<tr><td>Resilience-BLE-Lora-simple</td><td>3537-3743</td><td>8.7538</td><td>8.7538</td><td>5.973</td><td>5.973</td><td>6.9223</td><td>6.9223</td><td>7.5691*</td><td>8.5691</td></tr>
<tr><td>Energy-BLE-mit</td><td>3744-3950</td><td>0.1922</td><td>0.1922</td><td>0.1976</td><td>0.1976</td><td>0.2026</td><td>0.2026</td><td>0.2357</td><td>0.2357</td></tr>
<tr><td>Retransmissions-BLE-mit</td><td>3951-4157</td><td>9</td><td>9</td><td>5</td><td>5</td><td>8</td><td>8</td><td>7</td><td>7</td></tr>
<tr><td>Resilience-BLE-mit</td><td>4158-4364</td><td>7.404</td><td>7.404</td><td>5.3326</td><td>5.3326</td><td>9.4889</td><td>9.4889</td><td>7.8287</td><td>7.8287</td></tr>
<tr><td>Energy-Lora-mit</td><td>4365-4571</td><td>0.1435</td><td>0.1435</td><td>0.0962</td><td>0.0962</td><td>0.1805</td><td>0.1805</td><td>0.3907*</td><td>0.2907</td></tr>
<tr><td>Retransmissions-Lora-mit</td><td>4572-4778</td><td>7</td><td>7</td><td>7</td><td>7</td><td>7</td><td>7</td><td>4*</td><td>3</td></tr>
<tr><td>Resilience-Lora-mit</td><td>4779-4985</td><td>10.6602</td><td>10.6602</td><td>7.3443</td><td>7.3443</td><td>6.6008</td><td>6.6008</td><td>6.5938*</td><td>5.5938</td></tr>
</table>

## Figures 2-12 compared with the supplementary files

The bar charts (Figs. 2, 4, 5, 7, 8, 10) show each file as bars against "Device per hour"; Fig. 11 shows box plots and Fig. 12 histograms of the three "mit" energy files. The figures are raster images; each axis was calibrated from two of its labelled ticks, and each bar top, box edge or histogram bar was read off the image (`make_overlays.py`; tolerance ±1.5 pixels, given in axis units below). Rows 171-207 of each file are not plotted in the bar charts; bars shorter than an x-axis tick mark drawn over them were not measured.

| Fig. | panel (file) | what is compared | measured | reproduced cells agreeing | other cells agreeing | tolerance | note |
|---|---|---|---|---|---|---|---|
| 2 | Energy-BLE-simple | bars 1-170 | 169 | 167 of 167 | 2 of 2 | ±0.0133 | 1 bar under a tick mark |
| 2 | Energy-BLE-mit | bars 1-170 | 169 | 157 of 157 | 12 of 12 | ±0.0132 | 1 bar under a tick mark |
| 4 | Resilience-BLE-simple | bars 1-170 | 170 | 170 of 170 | 0 of 0 | ±0.2 |  |
| 4 | Resilience-BLE-mit | bars 1-170 | 170 | 169 of 169 | 1 of 1 | ±0.203 |  |
| 5 | Energy-Lora-simple | bars 1-170 | 170 | 159 of 159 | 11 of 11 | ±0.0129 | 12 bars cut at the axis top |
| 5 | Energy-Lora-mit | bars 1-170 | 170 | 162 of 162 | 8 of 8 | ±0.0128 |  |
| 7 | Resilience-Lora-simple | bars 1-170 | 170 | 170 of 170 | 0 of 0 | ±0.203 |  |
| 7 | Resilience-Lora-mit | bars 1-170 | 170 | 166 of 166 | 4 of 4 | ±0.203 |  |
| 8 | Energy-BLE-Lora-simple | bars 1-170 | 169 | 152 of 152 | 17 of 17 | ±0.0129 | 1 bar under a tick mark |
| 8 | Energy-BLE-Lora-mit | bars 1-170 | 167 | 156 of 156 | 11 of 11 | ±0.0129 | 3 bars under a tick mark |
| 10 | Resilience-BLE-Lora-simple | bars 1-170 | 170 | 166 of 166 | 4 of 4 | ±0.195 |  |
| 10 | Resilience-BLE-Lora-mit | bars 1-170 | 170 | 170 of 170 | 0 of 0 | ±0.195 |  |
| 11 | Energy-BLE-mit | box statistics | 5 | - | - | ±0.00193 | 5 of 5 agree; upper whisker row 126 (0.4919), not reproduced |
| 11 | Energy-Lora-mit | box statistics | 5 | - | - | ±0.00193 | 5 of 5 agree; upper whisker row 72 (0.4393), not reproduced |
| 11 | Energy-BLE-Lora-mit | box statistics | 5 | - | - | ±0.00193 | 5 of 5 agree; upper whisker row 9 (0.2915), not reproduced |
| 12 | Energy-BLE-mit | histogram | 10 | - | - | ±0.0804 | 10 of 10 bins; 7 values above 0.3 J (0 reproduced) |
| 12 | Energy-Lora-mit | histogram | 10 | - | - | ±0.0811 | 10 of 10 bins; 6 values above 0.3 J (0 reproduced) |
| 12 | Energy-BLE-Lora-mit | histogram | 10 | - | - | ±0.0804 | 10 of 10 bins (width 0.03 J); 11 values above 0.21 J (0 reproduced) |

- **Figs. 2, 4, 5, 7, 8, 10** plot rows 1-170 of the two files of each network; the x axes end at about 171, so rows 171-207 are not shown. Every measured bar equals its file value: 1,964 bars of reproduced cells and 70 bars of cells that do not reproduce (2,034 of 2,034). Where a cell does not reproduce, the bar has the published value, not the generated one. In Fig. 5 the 12 plotted values above 1 J run past the top of the axis.
- **Fig. 11** plots the three "mit" energy files: quartiles, medians and whisker ends all agree. The three upper whiskers (0.4919, 0.4393, 0.2915 J) are cells that do not reproduce; the generator ranges for these files end at 0.3, 0.3 and 0.2 J.
- **Fig. 12** plots the same three files: all 30 histogram bars agree. The bars above 0.3 J (BLE, LoRa) and above 0.21 J (BLE+LoRa) contain only cells that do not reproduce.

## Figure overlays

On the bar figures, a red dash marks each file value that the generator reproduces, a blue dash each value that does not, and a black × the generated value for that row; on Fig. 11 orange dashes are the quartiles and median recomputed from the file and red or blue dashes the whisker-end values; on Fig. 12 black lines are the histogram recomputed from the file.

![Fig. 2: published, and with the supplementary file values drawn on top](overlays/figure_2_overlay.png)
Fig. 2 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 4: published, and with the supplementary file values drawn on top](overlays/figure_4_overlay.png)
Fig. 4 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 5: published, and with the supplementary file values drawn on top](overlays/figure_5_overlay.png)
Fig. 5 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 7: published, and with the supplementary file values drawn on top](overlays/figure_7_overlay.png)
Fig. 7 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 8: published, and with the supplementary file values drawn on top](overlays/figure_8_overlay.png)
Fig. 8 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 10: published, and with the supplementary file values drawn on top](overlays/figure_10_overlay.png)
Fig. 10 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 11: published, and with the supplementary file values drawn on top](overlays/figure_11_overlay.png)
Fig. 11 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

![Fig. 12: published, and with the supplementary file values drawn on top](overlays/figure_12_overlay.png)
Fig. 12 of Del-Valle-Soto et al. 2025 (CC BY 4.0), with the supplementary file values drawn on top.

## Supporting observations (`python checks.py`)

1. **Flat distributions.** The reproduced cells of every energy and resilience file are spread evenly over the recipe's range (chi-square over 10 bins, p = 0.21 to 0.93). Energy-BLE-simple: mean 0.5017, SD 0.2916, range 0.0046-0.9961. The paper describes Fig. 12's BLE histogram as "a narrow and sharply peaked distribution" (Section 4.5).
2. **Stream layout.** Starts are 207 × k, or 207 × k + 18 after position 621; 207 draws are shared by two files, and 1,467 draws (621-638, 1053-1880, 2502-3122) are in no file.
3. **Cells that do not reproduce (104).** 76 in energy files, 17 in resilience files, 11 in retransmission files. Compared with the generated value as printed: one digit changed in 77, digits inserted in 6 (0.0720 printed as 0.3072), two digits changed in 7, other 3, and 11 integers. 81 of the 93 non-integer cells differ by a whole multiple of 0.1 or of 1. 63 of the 76 energy cells are in rows 9, 18, 27, ... (every 9th row). In the "mit" energy files 40 of 41 are higher than the generated value. Five retransmission cells lie outside the generator's integer range (for example 11 in Retransmissions-Lora-simple, range 3-10).
4. **The paper's statistics (Section 3.5)** recomputed from the files (Anderson-Darling at 5%, Levene with absolute deviations from the mean, Wilcoxon rank-sum with continuity correction):

   | data | network | AD before, after | Levene p | rank-sum p | paper: AD / Levene / test |
   |---|---|---|---|---|---|
   | Energy | BLE, LoRa, BLE-LoRa | 1, 1 | 0.00000 | 0.00000 | 1, 1 / 0.00000 / 0.00000 (all three) |
   | Retransmissions | BLE | 1, 1 | 0.54121 | 0.00000 | 1, 1 / 0.54121 / 0.00000 |
   | Retransmissions | LoRa | 1, 1 | 0.00000 | 0.00000 | 0, 1 / 0.19191 / 0.00205 |
   | Retransmissions | BLE-LoRa | 1, 1 | 0.00000 | 0.00040 | 1, 1 / 0.00000 / 0.00040 |

   The energy results and the BLE and BLE-LoRa retransmission results agree with the paper; the LoRa retransmission results do not. The BLE retransmission file has mean 4.063 before and 5.527 after mitigation; the paper says "with the mitigation strategy in place, the retransmission rate drops substantially" (Section 4.1).
5. **Bars shown.** The bar figures show 170 of each file's 207 values. Section 4.1 says energy data "are collected every hour over 24 h"; 207 = 9 × 23.
6. **Figure comparison.** 2,034 of 2,034 measured bars, 15 of 15 box statistics and 30 of 30 histogram bars agree with the files (table above).

## Not explained

- **104 cells** (`not_reproduced.csv`) differ from the generated value, by the patterns in check 3. They are not reproduced by any other recipe tried here; the figures plot them as published.
- **The 18 extra draws** at positions 621-638 and the unused draws 1053-1880 and 2502-3122 (four and three file lengths) are not in the supplementary files. The files Energy-BLE-simple and Energy-BLE-Lora-mit share draws 0-206; the program order that would give this is not known.
- **LoRa retransmission statistics.** The paper's Levene p = 0.19191, test p = 0.00205 and "normally distributed before mitigation" are not obtained from the published LoRa retransmission files, nor from the generated (unaltered) versions of those files.
- **Figs. 3, 6 and 9** (retransmissions) were not compared with the files; the six figures with the most reproduced cells, plus Figs. 11 and 12, were.

## Open checks

- Whether MATLAB's `randi([lo, hi], 207, 1)` after the same draws gives the integers `lo - 1 + ceil(k * rand)` was not run in MATLAB; the replay uses the `ceil` form, which reproduces 1,231 of 1,242 retransmission values.
- No earlier version (preprint, thesis or conference paper) of this work was looked for.
- The resilience files are not analysed statistically in the paper; check 4 of `checks.py` lists their results for reference only.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-17).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(26)` | `rng('default')`, then `0 + 0.2 * rand(26, 1)` | 0–25 | 25 of 25 |
| F1B2 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(44)` | `rng('default')`, then `0 + 0.2 * rand(44, 1)` | 27–43 | 17 of 17 |
| F1B3 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(71)` | `rng('default')`, then `0 + 0.2 * rand(71, 1)` | 54–70 | 17 of 17 |
| F1B4 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(98)` | `rng('default')`, then `0 + 0.2 * rand(98, 1)` | 81–97 | 17 of 17 |
| F1B5 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(116)` | `rng('default')`, then `0 + 0.2 * rand(116, 1)` | 99–115 | 17 of 17 |
| F1B6 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(134)` | `rng('default')`, then `0 + 0.2 * rand(134, 1)` | 117–133 | 17 of 17 |
| F1B7 | , column '0.1629' | `np.random.seed(5489)`, then `0 + 0.2 * np.random.random_sample(161)` | `rng('default')`, then `0 + 0.2 * rand(161, 1)` | 144–160 | 17 of 17 |
| F2B1 | , column '0.4882' | `np.random.seed(5489)`, then `0 + 0.5 * np.random.random_sample(3221)` | `rng('default')`, then `0 + 0.5 * rand(3221, 1)` | 3195–3220 | 26 of 26 |
| F2B2 | , column '0.4882' | `np.random.seed(5489)`, then `0 + 0.5 * np.random.random_sample(3290)` | `rng('default')`, then `0 + 0.5 * rand(3290, 1)` | 3267–3289 | 23 of 23 |
| F2B3 | , column '0.4882' | `np.random.seed(5489)`, then `0 + 0.5 * np.random.random_sample(3330)` | `rng('default')`, then `0 + 0.5 * rand(3330, 1)` | 3312–3329 | 18 of 18 |
| F2B4 | , column '0.4882' | `np.random.seed(5489)`, then `0 + 0.5 * np.random.random_sample(3158)` | `rng('default')`, then `0 + 0.5 * rand(3158, 1)` | 3141–3157 | 16 of 16 |
| F3B1 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3896)` | `rng('default')`, then `0 + 0.3 * rand(3896, 1)` | 3852–3895 | 43 of 43 |
| F3B2 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3951)` | `rng('default')`, then `0 + 0.3 * rand(3951, 1)` | 3924–3950 | 27 of 27 |
| F3B3 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3806)` | `rng('default')`, then `0 + 0.3 * rand(3806, 1)` | 3789–3805 | 17 of 17 |
| F3B4 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3824)` | `rng('default')`, then `0 + 0.3 * rand(3824, 1)` | 3807–3823 | 17 of 17 |
| F3B5 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3842)` | `rng('default')`, then `0 + 0.3 * rand(3842, 1)` | 3825–3841 | 17 of 17 |
| F3B6 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3758)` | `rng('default')`, then `0 + 0.3 * rand(3758, 1)` | 3744–3757 | 14 of 14 |
| F3B7 | , column '0.1922' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(3906)` | `rng('default')`, then `0 + 0.3 * rand(3906, 1)` | 3897–3905 | 9 of 9 |
| F4B1 | , column '0.8147' | `np.random.seed(5489)`, then `0 + 1 * np.random.random_sample(197)` | `rng('default')`, then `0 + 1 * rand(197, 1)` | 71–196 | 126 of 126 |
| F4B2 | , column '0.8147' | `np.random.seed(5489)`, then `0 + 1 * np.random.random_sample(56)` | `rng('default')`, then `0 + 1 * rand(56, 1)` | 0–55 | 56 of 56 |
| F4B3 | , column '0.8147' | `np.random.seed(5489)`, then `0 + 1 * np.random.random_sample(70)` | `rng('default')`, then `0 + 1 * rand(70, 1)` | 57–69 | 13 of 13 |
| F4B4 | , column '0.8147' | `np.random.seed(5489)`, then `0 + 1 * np.random.random_sample(207)` | `rng('default')`, then `0 + 1 * rand(207, 1)` | 198–206 | 9 of 9 |
| F5B1 | , column '0.1435' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(4544)` | `rng('default')`, then `0 + 0.3 * rand(4544, 1)` | 4491–4543 | 53 of 53 |
| F5B2 | , column '0.1435' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(4481)` | `rng('default')`, then `0 + 0.3 * rand(4481, 1)` | 4446–4480 | 35 of 35 |
| F5B3 | , column '0.1435' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(4409)` | `rng('default')`, then `0 + 0.3 * rand(4409, 1)` | 4383–4408 | 26 of 26 |
| F5B4 | , column '0.1435' | `np.random.seed(5489)`, then `0 + 0.3 * np.random.random_sample(4445)` | `rng('default')`, then `0 + 0.3 * rand(4445, 1)` | 4419–4444 | 25 of 25 |
| F6B1 | , column '0.4482' | `np.random.seed(5489)`, then `0 + 1.1 * np.random.random_sample(2087)` | `rng('default')`, then `0 + 1.1 * rand(2087, 1)` | 2016–2086 | 71 of 71 |
| F6B2 | , column '0.4482' | `np.random.seed(5489)`, then `0 + 1.1 * np.random.random_sample(2006)` | `rng('default')`, then `0 + 1.1 * rand(2006, 1)` | 1972–2005 | 34 of 34 |
| F6B3 | , column '0.4482' | `np.random.seed(5489)`, then `0 + 1.1 * np.random.random_sample(1963)` | `rng('default')`, then `0 + 1.1 * rand(1963, 1)` | 1944–1962 | 19 of 19 |
| F6B4 | , column '0.4482' | `np.random.seed(5489)`, then `0 + 1.1 * np.random.random_sample(1916)` | `rng('default')`, then `0 + 1.1 * rand(1916, 1)` | 1898–1915 | 18 of 18 |
| F6B5 | , column '0.4482' | `np.random.seed(5489)`, then `0 + 1.1 * np.random.random_sample(1934)` | `rng('default')`, then `0 + 1.1 * rand(1934, 1)` | 1917–1933 | 17 of 17 |
| F7B1 | , column '6.8734' | `np.random.seed(5489)`, then `4 + 4 * np.random.random_sample(621)` | `rng('default')`, then `4 + 4 * rand(621, 1)` | 414–620 | 207 of 207 |
| F8B1 | , column '8.7538' | `np.random.seed(5489)`, then `4 + 5 * np.random.random_sample(3710)` | `rng('default')`, then `4 + 5 * rand(3710, 1)` | 3567–3709 | 142 of 142 |
| F8B2 | , column '8.7538' | `np.random.seed(5489)`, then `4 + 5 * np.random.random_sample(3742)` | `rng('default')`, then `4 + 5 * rand(3742, 1)` | 3711–3741 | 31 of 31 |
| F8B3 | , column '8.7538' | `np.random.seed(5489)`, then `4 + 5 * np.random.random_sample(3556)` | `rng('default')`, then `4 + 5 * rand(3556, 1)` | 3545–3555 | 11 of 11 |
| F8B4 | , column '8.7538' | `np.random.seed(5489)`, then `4 + 5 * np.random.random_sample(3566)` | `rng('default')`, then `4 + 5 * rand(3566, 1)` | 3557–3565 | 9 of 9 |
| F9B1 | , column '7.404' | `np.random.seed(5489)`, then `5 + 5 * np.random.random_sample(4313)` | `rng('default')`, then `5 + 5 * rand(4313, 1)` | 4158–4312 | 155 of 155 |
| F9B2 | , column '7.404' | `np.random.seed(5489)`, then `5 + 5 * np.random.random_sample(4347)` | `rng('default')`, then `5 + 5 * rand(4347, 1)` | 4314–4346 | 33 of 33 |
| F9B3 | , column '7.404' | `np.random.seed(5489)`, then `5 + 5 * np.random.random_sample(4363)` | `rng('default')`, then `5 + 5 * rand(4363, 1)` | 4348–4362 | 15 of 15 |
| F10B1 | , column '9.4054' | `np.random.seed(5489)`, then `3.5 + 8.5 * np.random.random_sample(1053)` | `rng('default')`, then `3.5 + 8.5 * rand(1053, 1)` | 846–1052 | 207 of 207 |
| F11B1 | , column '10.6602' | `np.random.seed(5489)`, then `5 + 7 * np.random.random_sample(4881)` | `rng('default')`, then `5 + 7 * rand(4881, 1)` | 4779–4880 | 102 of 102 |
| F11B2 | , column '10.6602' | `np.random.seed(5489)`, then `5 + 7 * np.random.random_sample(4985)` | `rng('default')`, then `5 + 7 * rand(4985, 1)` | 4907–4984 | 77 of 77 |
| F11B3 | , column '10.6602' | `np.random.seed(5489)`, then `5 + 7 * np.random.random_sample(4906)` | `rng('default')`, then `5 + 7 * rand(4906, 1)` | 4893–4905 | 13 of 13 |
| F11B4 | , column '10.6602' | `np.random.seed(5489)`, then `5 + 7 * np.random.random_sample(4892)` | `rng('default')`, then `5 + 7 * rand(4892, 1)` | 4882–4891 | 10 of 10 |
| F12B1 | , column '5.6321' | `np.random.seed(5489)`, then `4 + 12 * np.random.random_sample(2495)` | `rng('default')`, then `4 + 12 * rand(2495, 1)` | 2295–2494 | 200 of 200 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `datav2_supplement.csv` | the 18 supplementary files, transcribed (207 rows × 18 columns) |
| `transcribe_supplement.py` | writes `datav2_supplement.csv` from the unzipped supplement in `sources/` |
| `replay.py` | regenerates every value with NumPy and compares; writes `compare.csv` and `not_reproduced.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave (Octave loads MATLAB's default state from the text file) |
| `compare.csv` | file, row, stream position, published, generated (exact), diff for the 3,622 reproduced cells |
| `not_reproduced.csv` | the 104 cells that differ, with the generated value |
| `checks.py` | distributions, stream layout, the differing cells, the paper's statistics, figure comparison |
| `make_overlays.py` | reads the published figure images, measures bars, boxes and histograms, writes `overlays/` and `figure_comparison.csv` |
| `figure_comparison.csv` | per-panel agreement between the figures and the files |
| `overlays/figure_<N>_overlay.png` | the published figures with the file values drawn on top |
| `readme_tables.py` | prints the README's tables from the CSV files |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py    # needs the figure images in sources/ (see the script)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding; Acknowledgments). "This research received no external funding." "This work was supported in part by collaboration with the RITACI CYTED program."
