% Regenerate the Vout column of the Fig. 3d source data (fig3d.txt) and compare every cell.
% MATLAB's default stream (rng('default'), Mersenne Twister seed 5489). GNU Octave loads
% the same generator state from mt19937_seed5489_state.txt.
% Run: octave --no-gui replay.m   (or run replay in MATLAB)

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end

skipped = rand(4096, 1);              % draws 0-4095: not in the file
vout = 0.01 * rand(119, 1);           % draws 4096-4214: Vout, file rows 2-120
pulse_rows = [94 96 98 100 102 104];  % file rows set to 5 (the output pulses)
vout(pulse_rows - 1) = 5;

% published values: column 'Vout' of fig3d.csv
fid = fopen('fig3d.csv', 'r');
fgetl(fid);
pub = zeros(119, 1); rows = zeros(119, 1);
for i = 1:119
  parts = strsplit(fgetl(fid), ',', 'CollapseDelimiters', false);
  rows(i) = str2double(parts{1});
  pub(i) = str2double(parts{7});
end
fclose(fid);

printed = zeros(119, 1);
for i = 1:119
  printed(i) = str2double(sprintf('%.3g', vout(i)));   % 3 significant figures, as printed
end
is_pulse = ismember(rows, pulse_rows);
ok = printed == pub;
fprintf('pulses: %d of %d equal 5\n', nnz(ok & is_pulse), nnz(is_pulse));
fprintf('%d of %d baseline cells reproduced in MATLAB/Octave.\n', nnz(ok & ~is_pulse), nnz(~is_pulse));
