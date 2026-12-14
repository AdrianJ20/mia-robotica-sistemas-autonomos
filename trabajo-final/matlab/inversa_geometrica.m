function q = inversa_geometrica(xyz, p, codo, cintura)
%INVERSA_GEOMETRICA Inversa geometrica, espejo de cinematica.inversa en python.
% codo: signo de sin(q3), +1 o -1. cintura: +1 usa atan2(y, x); -1 le suma pi.
% Da error fuera de alcance o sobre el eje de q1.
x = xyz(1);  y = xyz(2);  z = xyz(3);
if hypot(x, y) < 1e-9
    error('La punta esta en el eje de q1: q1 no queda determinado.')
end
q1 = atan2(y, x);
if cintura <= 0
    q1 = q1 + pi;
end
a = x * cos(q1) + y * sin(q1);
zp = z - p.l1;
c3 = (a^2 + zp^2 - p.l2^2 - p.l3^2) / (2 * p.l2 * p.l3);
if abs(c3) > 1 + 1e-9
    error('Fuera de alcance: el codo no cierra para ese punto.')
end
c3 = min(max(c3, -1), 1);
s3 = codo * sqrt(1 - c3^2);
q3 = atan2(s3, c3);
q2 = atan2(zp, a) - atan2(p.l3 * s3, p.l2 + p.l3 * c3);
q = [atan2(sin(q1), cos(q1)); q2; q3];
end
