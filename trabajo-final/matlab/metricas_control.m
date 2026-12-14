function m = metricas_control(res, tarea, p, tau_max)
%METRICAS_CONTROL Metricas de la corrida: errores en grados y mm, saturacion, energia.
% Espejo de control.metricas. Energia = integral de |tau . qd| dt (trapecio).
if nargin < 4 || isempty(tau_max), tau_max = 5; end
dt = res.t(2) - res.t(1);
e = rad2deg(res.q - res.q_ref);
ep = 1e3 * sqrt(sum((punta_robot(res.q, p) - punta_robot(res.q_ref, p)).^2, 1));
pot = abs(sum(res.tau .* res.qd, 1));
sat = any(abs(res.tau) >= tau_max - 1e-9, 1);
[~, i_suelta] = min(abs(res.t - tarea.t_suelta));
m.rmse_q_deg = sqrt(mean(e(:).^2));
m.max_q_deg = max(abs(e(:)));
m.rmse_punta_mm = sqrt(mean(ep.^2));
m.max_punta_mm = max(ep);
m.error_suelta_mm = ep(i_suelta);
m.max_tau = max(abs(res.tau), [], 2);
m.frac_saturacion = mean(sat);
m.energia_J = dt * (sum(pot) - 0.5 * (pot(1) + pot(end)));
end
