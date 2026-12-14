function E = energia_total(q, qd, p)
%ENERGIA_TOTAL Cinetica + gravitatoria + resortes, J.
D = modelo_dinamico(q, qd, p);
alturas = [p.cm1(2);
           p.l1 + p.cm2(1) * sin(q(2));
           p.l1 + p.l2 * sin(q(2)) + p.cm3(1) * sin(q(2) + q(3))];
Vg = p.g * [p.m1, p.m2, p.m3] * alturas;
E = 0.5 * qd' * D * qd + Vg + 0.5 * sum(p.k .* q.^2);
end
