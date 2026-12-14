function [Mp, Gp] = modelo_paper(q, p)
%MODELO_PAPER M del Apendice A y G de la ecuacion (22), tal como las imprime el paper.
% Sirve para contrastar; no es el modelo que se usa. Y2 = Y3 = Z2 = Z3 = 0
% por la Tabla 2. Transcripcion directa, no llama a modelo_dinamico.
%
% Lecturas de erratas:
% - (A1) empieza con I2yy, que ya aparece con C2^2: se lee I1yy. Su termino
%   m1 Z3^2 se lee m1 Z1^2.
% - (A8) M32 no es dimensionalmente correcta (masa por largo): M32 = M23.
% En M el paper ubica el centro de masa a l + X de la articulacion anterior;
% en G (y en la potencial (15)) lo ubica en la punta del eslabon.

s2 = sin(q(2));  c2 = cos(q(2));
s3 = sin(q(3));  c3 = cos(q(3));
s23 = sin(q(2) + q(3));  c23 = cos(q(2) + q(3));

l2 = p.l2;  l3 = p.l3;
x1 = p.cm1(1);  z1 = p.cm1(3);
x2 = p.cm2(1);  x3 = p.cm3(1);
m1 = p.m1;  m2 = p.m2;  m3 = p.m3;
i1 = diag(p.I1);  i2 = diag(p.I2);  i3 = diag(p.I3);

m11 = i1(2) + m2 * (l2 * c2 + x2 * c2)^2 + m1 * x1^2 + m1 * z1^2 ...
    + i3(2) * c23^2 + i3(1) * s23^2 + i2(2) * c2^2 + i2(1) * s2^2 ...
    + m3 * (l3 * c23 + x3 * c23 + l2 * c2)^2;                          % (A1)
m22 = i2(3) + i3(3) + m3 * ((l3 + x3 + l2 * c3)^2 + (l2 * s3)^2) ...
    + m2 * (l2 + x2)^2;                                                % (A5)
m23 = i3(3) + m3 * (l3 + x3) * (l3 + x3 + l2 * c3);                    % (A6)
m33 = i3(3) + m3 * (l3 + x3)^2;                                        % (A9)
Mp = [m11, 0, 0; 0, m22, m23; 0, m23, m33];

Gp = [0;
      p.g * m3 * (l3 * c23 + l2 * c2) + p.g * l2 * m2 * c2;
      p.g * l3 * m3 * c23];                                            % (22)
end
