function [q, qd, qdd] = referencia_tarea(t, tarea)
%REFERENCIA_TAREA Referencia articular en el instante t (escalar): quintica por tramo.
% Despues de t_tramos(end) se queda en el ultimo punto. Salidas 3x1.
tb = tarea.t_tramos;
if t >= tb(end)
    q = tarea.puntos(:, end);
    qd = zeros(3, 1);
    qdd = zeros(3, 1);
    return
end
i = min(find(tb <= t, 1, 'last'), numel(tb) - 1);
[q, qd, qdd] = quintica(tarea.puntos(:, i), tarea.puntos(:, i + 1), tarea.duraciones(i), t - tb(i));
end
