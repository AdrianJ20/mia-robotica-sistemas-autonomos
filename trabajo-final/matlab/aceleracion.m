function qdd = aceleracion(q, qd, tau, p)
%ACELERACION Dinamica directa: qdd = D \ (tau - C qd - G - k q - c qd), rad/s^2.
[D, C, G] = modelo_dinamico(q, qd, p);
qdd = D \ (tau - C * qd - G - p.k .* q - p.c .* qd);
end
