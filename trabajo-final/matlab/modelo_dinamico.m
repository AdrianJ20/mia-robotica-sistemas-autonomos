function [D, C, G, dD] = modelo_dinamico(q, qd, p)
%MODELO_DINAMICO D, C y G del brazo de 3 GDL en forma cerrada.
% Es el modelo de Lagrange de modelar_3gdl.m, ya simplificado a mano para
% simular sin Symbolic Math Toolbox. La forma cerrada se comprueba contra
% el simbolico en simular_fase1 y en python/test_dinamica.py.
%
% q, qd: 3x1, rad y rad/s.  dD(:,:,i) es la derivada de D respecto de q(i).

s2 = sin(q(2));  c2 = cos(q(2));
s3 = sin(q(3));  c3 = cos(q(3));
s23 = sin(q(2) + q(3));  c23 = cos(q(2) + q(3));

l2 = p.l2;
x1 = p.cm1(1);  z1 = p.cm1(3);
x2 = p.cm2(1);  x3 = p.cm3(1);
m1 = p.m1;  m2 = p.m2;  m3 = p.m3;
i1 = diag(p.I1);  i2 = diag(p.I2);  i3 = diag(p.I3);

r3 = l2 * c2 + x3 * c23;   % radio del centro de masa 3 respecto de z0, m

%% Matriz de inercia
d11 = i1(2) + m1 * (x1^2 + z1^2) ...
    + i2(1) * s2^2 + i2(2) * c2^2 + m2 * x2^2 * c2^2 ...
    + i3(1) * s23^2 + i3(2) * c23^2 + m3 * r3^2;
d22 = i2(3) + m2 * x2^2 + i3(3) + m3 * (l2^2 + x3^2 + 2 * l2 * x3 * c3);
d23 = i3(3) + m3 * (x3^2 + l2 * x3 * c3);
d33 = i3(3) + m3 * x3^2;
D = [d11, 0, 0; 0, d22, d23; 0, d23, d33];

%% Derivadas de D (D no depende de q1)
dD = zeros(3, 3, 3);
giro3 = 2 * s23 * c23 * (i3(1) - i3(2));
dD(1, 1, 2) = 2 * s2 * c2 * (i2(1) - i2(2)) - 2 * m2 * x2^2 * s2 * c2 ...
            + giro3 - 2 * m3 * r3 * (l2 * s2 + x3 * s23);
dD(1, 1, 3) = giro3 - 2 * m3 * r3 * x3 * s23;
dD(2, 2, 3) = -2 * m3 * l2 * x3 * s3;
dD(2, 3, 3) = -m3 * l2 * x3 * s3;
dD(3, 2, 3) = dD(2, 3, 3);

%% Coriolis por simbolos de Christoffel
% C(kk,j) = sum_i 1/2 (dD(kk,j,i) + dD(kk,i,j) - dD(i,j,kk)) qd(i)
C = zeros(3);
for kk = 1:3
    for j = 1:3
        s = 0;
        for i = 1:3
            s = s + 0.5 * (dD(kk, j, i) + dD(kk, i, j) - dD(i, j, kk)) * qd(i);
        end
        C(kk, j) = s;
    end
end

%% Gravedad: q1 es vertical y no recibe par de gravedad
G = p.g * [0;
           m2 * x2 * c2 + m3 * (l2 * c2 + x3 * c23);
           m3 * x3 * c23];
end
