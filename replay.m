% Regenerate the Source Data cells of Li, Liu, Du & Cao (2023), Nat. Commun. 14:5700, that a
% random-number generator reproduces ('Fig. 3e' and 'Fig. s11'), and compare every one with the
% published value. Runs in MATLAB and in GNU Octave.
%
% In MATLAB the whole recipe is two fresh sessions' worth of rng('default'):
%
%   rng('default'); z = randn(9486,1);            % Fig. 3e
%   orig   = 0.68 + 0.1*reshape(z(7751:8618),31,28);
%   decrem = 0.71 + 0.1*reshape(z(8619:9486),31,28);
%   (values above 0.95 are set to 0.9, values below 0.4 to 0.4)
%
%   rng('default'); u = rand(3095,1);             % Fig. s11, draws 6-3095 (the first 5 are not shown)
%   FBA = [0.8+0.25*u(6:630); 0.45+0.1*u(631:938); 0.001*u(939:1035)];    % 1,030 rows, 1,029 shown
%   MOMA = [0.9+0.25*u(1036:1285); 0.45+0.1*u(1286:1930); 0.001*u(1931:2065)];
%   Decrem = [0.8+0.3*u(2066:2515); 0.4+0.2*u(2516:2975); 0.001*u(2976:3095)];
%
% MATLAB also checks its randn against matlab_randn_seed0.csv. Octave's rand reproduces MATLAB's
% stream after loading the Mersenne Twister state in mt19937_seed5489_state.txt, but Octave's
% randn uses a different transform, so under Octave the randn values are read from
% matlab_randn_seed0.csv (exported from MATLAB R2026b, Update 1).

e = dlmread('matlab_randn_seed0.csv', ',', 1, 0);
if exist('OCTAVE_VERSION', 'builtin')
  z = e(:, 2);
  rand('state', load('mt19937_seed5489_state.txt'));
  src = 'Octave: Fig. 3e randn read from matlab_randn_seed0.csv, Fig. s11 rand from the MT19937 state';
else
  rng('default');
  z = randn(9486, 1);
  fprintf('MATLAB randn equals matlab_randn_seed0.csv: %d\n', isequal(z, e(:, 2)));
  rng('default');
  src = 'MATLAB: rng(''default''); randn; rand';
end
u = rand(3095, 1);

% values above 0.95 become 0.9, values below 0.4 become 0.4
bounds = @(g) (g > 0.95) * 0.9 + (g < 0.4) * 0.4 + (g <= 0.95 & g >= 0.4) .* g;
% Excel stores 15 significant digits: 'within' = agree to 14 digits and differ by at most one unit
% in the 15th (plus one double step); 'same15' = equal to the generated value rounded to 15 significant digits
within = @(pub, gen) abs(pub - gen) <= 10 .^ (floor(log10(abs(pub))) - 14) + eps(abs(pub));
same15 = @(pub, gen) arrayfun(@(g) str2double(sprintf('%.14e', g)), gen) == pub;

ok = 0; n = 0; ex = 0;

% --- Fig. 3e
orig = bounds(0.68 + 0.1 * reshape(z(7751:8618), 31, 28));
decrem = bounds(0.71 + 0.1 * reshape(z(8619:9486), 31, 28));
pub = dlmread('fig_3e_original_iml1515.csv', ',', 1, 1);
k = within(pub, orig);
fprintf('Fig. 3e, original iML1515: %d of %d cells reproduced\n', nnz(k), numel(k));
ok = ok + nnz(k); n = n + numel(k);
ex = ex + nnz(same15(pub, orig));
pub = dlmread('fig_3e_decrem.csv', ',', 1, 1);
k = within(pub, decrem);
fprintf('Fig. 3e, Decrem: %d of %d cells reproduced\n', nnz(k), numel(k));
ok = ok + nnz(k); n = n + numel(k);
ex = ex + nnz(same15(pub, decrem));

% --- Fig. s11 (columns of 1,030 rows; the sheet shows the first 1,029)
cols = {'FBA', 'MOMA', 'Decrem'};
gen = {[0.8 + 0.25*u(6:630); 0.45 + 0.1*u(631:938); 0.001*u(939:1035)], ...
       [0.9 + 0.25*u(1036:1285); 0.45 + 0.1*u(1286:1930); 0.001*u(1931:2065)], ...
       [0.8 + 0.3*u(2066:2515); 0.4 + 0.2*u(2516:2975); 0.001*u(2976:3095)]};
s11 = dlmread('fig_s11.csv', ',', 1, 1);       % growth rate, FBA, MOMA, Decrem
for j = 1:3
  k = within(s11(:, j + 1), gen{j}(1:1029));
  fprintf('Fig. s11, %s: %d of %d cells reproduced\n', cols{j}, nnz(k), numel(k));
  ok = ok + nnz(k); n = n + numel(k);
ex = ex + nnz(same15(s11(:, j + 1), gen{j}(1:1029)));
end
fprintf('(%s)\n', src);
fprintf('\n%d of %d cells agree in all 15 stored significant digits; the other %d differ by one in the 15th digit.\n', ex, n, n - ex);
fprintf('%d of %d published cells reproduced to 14 significant digits or better in MATLAB/Octave (Fig. 3e both blocks, Fig. s11 FBA, MOMA, Decrem).\n', ok, n);
if ok ~= n
  exit(1);
end
