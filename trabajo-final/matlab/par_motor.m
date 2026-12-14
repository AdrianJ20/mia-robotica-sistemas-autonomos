function tau = par_motor(q, qd, qdd, p)
%PAR_MOTOR Dinamica inversa: tau = D qdd + C qd + G + k q + c qd, N m.
[D, C, G] = modelo_dinamico(q, qd, p);
tau = D * qdd + C * qd + G + p.k .* q + p.c .* qd;
end
