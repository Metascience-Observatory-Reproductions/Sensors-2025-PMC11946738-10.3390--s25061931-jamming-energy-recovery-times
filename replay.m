% Replay the 18 supplementary files of Del-Valle-Soto et al., Sensors 2025, 25(6), 1931,
% from MATLAB's default random stream. Runs in MATLAB and in GNU Octave:
%   octave --no-gui --quiet replay.m
% In Octave the MATLAB default state (Mersenne Twister, seed 5489) is loaded from
% mt19937_seed5489_state.txt; in MATLAB rng('default') gives the same stream.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(4986, 1);   % u(1) is stream position 0

% Columns of datav2_supplement.csv (after the row number), in this order:
names = {'Energy-BLE-simple', 'Energy-BLE-mit', 'Energy-Lora-simple', 'Energy-Lora-mit', ...
         'Energy-BLE-Lora-simple', 'Energy-BLE-Lora-mit', ...
         'Retransmissions-BLE-simple', 'Retransmissions-BLE-mit', 'Retransmissions-Lora-simple', ...
         'Retransmissions-Lora-mit', 'Retransmissions-BLE-Lora-simple', 'Retransmissions-BLE-Lora-mit', ...
         'Resilience-BLE-simple', 'Resilience-BLE-mit', 'Resilience-Lora-simple', 'Resilience-Lora-mit', ...
         'Resilience-BLE-Lora-simple', 'Resilience-BLE-Lora-mit'};
% first stream position (0-based), kind (1 = a + b*u, 2 = integers lo..hi), then a, b or lo, hi
recipe = [   0 1 0   1.0;  3744 1 0   0.3;  1881 1 0   1.1;  4365 1 0   0.3;
          3123 1 0   0.5;     0 1 0   0.2;
           639 2 1   8;    3951 2 2   9;    2088 2 3  10;   4572 2 3   8;
          3330 2 2   7;     207 2 3   5;
           846 1 3.5 8.5;  4158 1 5   5;    2295 1 4  12;   4779 1 5   7;
          3537 1 4   5;     414 1 4   4];
expected_not_reproduced = [3 14 12 12 20 15  0 2 2 5 2 0  0 3 2 5 7 0];

d = csvread('datav2_supplement.csv', 1, 0);
pub = d(:, 2:end);
ok = 0; claimed = 0; failed = false;
for j = 1:18
  draws = u(recipe(j, 1) + (1:207));
  if recipe(j, 2) == 1
    g = recipe(j, 3) + recipe(j, 4) * draws;
    printed = round(g * 1e4) / 1e4;
  else
    lo = recipe(j, 3); hi = recipe(j, 4);
    printed = lo - 1 + ceil((hi - lo + 1) * draws);
  end
  k = abs(pub(:, j) - printed) < 1e-9;
  fprintf('%-34s %3d of 207\n', names{j}, nnz(k));
  if 207 - nnz(k) ~= expected_not_reproduced(j)
    failed = true;
  end
  ok = ok + nnz(k);
  claimed = claimed + 207 - expected_not_reproduced(j);
end
fprintf('%d of %d claimed values reproduced in MATLAB/Octave (3726 values in 18 files examined).\n', ok, claimed);
if failed || ok ~= claimed
  exit(1);
end
