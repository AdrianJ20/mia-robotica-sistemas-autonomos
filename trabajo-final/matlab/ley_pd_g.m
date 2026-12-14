function tau = ley_pd_g(t, x, tarea, p_modelo, g)
%LEY_PD_G PD + gravedad: tau = Kp e + Kd ed + G(q) + k q, sin saturar.
% x = [q; qd] (6x1). g: ganancias (kp_pd, kd_pd). Espejo de control.ley_pd_g.
q = x(1:3);  qd = x(4:6);
[qr, qdr] = referencia_tarea(t, tarea);
[~, ~, G] = modelo_dinamico(q, qd, p_modelo);
tau = g.kp_pd .* (qr - q) + g.kd_pd .* (qdr - qd) + G + p_modelo.k .* q;
end
