function p = parametros_final()
%PARAMETROS_FINAL Parametros de la Tabla 2 de Ramzy, Hammad y Maged (2024).
% Largos en m, masas en kg, inercias en kg m^2. Productos de inercia en
% cero, como dice el paper. Mismos valores que modelar_3gdl.m y que
% python/dinamica.py.
%
% Supuestos: k en N m/rad y c en N m s/rad (el paper no imprime las
% unidades); g = 9.81 m/s^2 (la Tabla 2 no trae la gravedad); limites
% articulares del parcial (el paper no los publica).

p.l1 = 0.04;
p.l2 = 0.29;        % valor publicado; no se cambia a 0.295
p.l3 = 0.240;

p.m1 = 0.77189;
p.m2 = 0.215;
p.m3 = 0.14752;

% Centros de masa (X, Y, Z). Eslabon 1: Y1 es la altura y Z1 el
% desplazamiento al costado. Eslabones 2 y 3: a lo largo del eslabon,
% medido desde la articulacion anterior.
p.cm1 = [0; 0.04; 0.0245];
p.cm2 = [0.157; 0; 0];
p.cm3 = [0.125; 0; 0];

p.I1 = diag([2.47e-4, 1.83e-3, 1.86e-3]);
p.I2 = diag([3.82e-5, 1.60e-3, 1.59e-3]);
p.I3 = diag([4.26e-5, 7.45e-4, 7.25e-4]);

p.k = 1.66 * ones(3, 1);
p.c = 1.30 * ones(3, 1);
p.g = 9.81;

p.limites = deg2rad([-180, 180; -30, 90; -120, 120]);
end
