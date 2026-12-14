function [q, qd, qdd] = quintica(qi, qf, tf, t)
%QUINTICA Interpolador quintico articular, velocidad y aceleracion nulas en los extremos.
% qi, qf: 3x1, rad. t: fila de instantes, s. Devuelve matrices 3 x numel(t).
% Fuera de [0, tf] la referencia se queda en el extremo.
s = min(max(t(:).' / tf, 0), 1);
dq = qf(:) - qi(:);
q = qi(:) + dq .* (10 * s.^3 - 15 * s.^4 + 6 * s.^5);
qd = dq .* (30 * s.^2 - 60 * s.^3 + 30 * s.^4) / tf;
qdd = dq .* (60 * s - 180 * s.^2 + 120 * s.^3) / tf^2;
end
