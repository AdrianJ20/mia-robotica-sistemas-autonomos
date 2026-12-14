function tau = ley_par_calculado(t, x, tarea, p_modelo, g, compensacion)
%LEY_PAR_CALCULADO Par calculado: tau = par_motor(q, qd, qdd_d + Kd ed + Kp e), sin saturar.
% compensacion (opcional): handle @(t, q, qd, qdd_ref) -> dtau 3x1, se suma al par.
% Espejo de control.ley_par_calculado.
q = x(1:3);  qd = x(4:6);
[qr, qdr, qddr] = referencia_tarea(t, tarea);
a = qddr + g.kd_ct .* (qdr - qd) + g.kp_ct .* (qr - q);
tau = par_motor(q, qd, a, p_modelo);
if nargin > 5 && ~isempty(compensacion)
    tau = tau + compensacion(t, q, qd, qddr);
end
end
