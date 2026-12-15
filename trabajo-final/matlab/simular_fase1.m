%% Trabajo final, fase 1: modelo dinamico integrado y validado
% Brazo de 3 GDL de Ramzy, Hammad y Maged (2024), Tabla 2.
%
% 1. Forma cerrada de D, C y G contra los numeros del simbolico (modelar_3gdl.m).
% 2. Propiedad de antisimetria de Dpunto - 2C.
% 3. Conservacion de la energia con ode45 (c = 0, tau = 0).
% 4. Respuesta libre amortiguada: la energia no puede crecer.
% 5. Movimiento del ensayo dinamico del paper: par inverso y vuelta por ode45.
% 6. Contraste con el modelo que imprime el paper (Apendice A y ec. (22)).
%
% Correr desde esta carpeta. No hace falta ningun toolbox.

clear
clc
close all

p = parametros_final();
figs = gobjects(0, 1);   % figuras que se exportan al final
nombres = {};

%% 1. Contra el simbolico de modelar_3gdl.m
% Valores que imprime modelar_3gdl.m en la postura de comprobacion del parcial.
q0 = [0.4; 0.7; -0.8];
[D0, ~, G0] = modelo_dinamico(q0, zeros(3, 1), p);
tau0 = par_motor(q0, zeros(3, 1), zeros(3, 1), p);
D_sim = [0.0248, 0, 0; 0, 0.0298, 0.0068; 0, 0.0068, 0.0030];
G_sim = [0; 0.754; 0.180];
tau_sim = [0.664; 1.916; -1.148];

fprintf('1. Forma cerrada contra el simbolico, q = (0.4, 0.7, -0.8) rad\n')
disp(D0)
fprintf('   max |D - D simbolico|     = %.1e kg m^2 (el simbolico imprime 4 decimales)\n', max(abs(D0 - D_sim), [], 'all'))
fprintf('   G = [% .4f % .4f % .4f] N m, max |dif| = %.1e\n', G0, max(abs(G0 - G_sim)))
fprintf('   par en reposo = [% .4f % .4f % .4f] N m, max |dif| = %.1e\n', tau0, max(abs(tau0 - tau_sim)))

%% 2. Dpunto - 2C antisimetrica
rng(7)
peor = 0;
for n = 1:20
    q = (2 * rand(3, 1) - 1) * pi;
    qd = (2 * rand(3, 1) - 1) * 2;
    [~, C, ~, dD] = modelo_dinamico(q, qd, p);
    Dpunto = dD(:, :, 1) * qd(1) + dD(:, :, 2) * qd(2) + dD(:, :, 3) * qd(3);
    N = Dpunto - 2 * C;
    peor = max(peor, max(abs(N + N'), [], 'all'));
end
fprintf('\n2. max |N + N''| con N = Dpunto - 2C, 20 estados = %.1e\n', peor)

%% 3. Energia sin amortiguamiento ni par
p_cons = p;
p_cons.c = zeros(3, 1);
x0 = [0.3; 1.2; -0.5; 0.5; -0.3; 0.8];
opts = odeset('RelTol', 1e-10, 'AbsTol', 1e-12);
libre = @(t, x) [x(4:6); aceleracion(x(1:3), x(4:6), zeros(3, 1), p_cons)];
[t3, x3] = ode45(libre, [0, 5], x0, opts);
E3 = zeros(numel(t3), 1);
for n = 1:numel(t3)
    E3(n) = energia_total(x3(n, 1:3)', x3(n, 4:6)', p_cons);
end
deriva = max(abs(E3 - E3(1))) / abs(E3(1));
fprintf('\n3. Conservacion: E inicial = %.6f J, deriva relativa maxima = %.2e\n', E3(1), deriva)

figs(end + 1) = figura_clara('Name', 'Energia sin amortiguamiento');
plot(t3, (E3 - E3(1)) / abs(E3(1)), 'LineWidth', 1.2)
grid on
xlabel('t (s)')
ylabel('(E - E_0) / E_0')
title('Conservacion de la energia, c = 0 y \tau = 0')
nombres{end + 1} = 'f1_01_energia_conservada';

%% 4. Respuesta libre amortiguada
amort = @(t, x) [x(4:6); aceleracion(x(1:3), x(4:6), zeros(3, 1), p)];
[t4, x4] = ode45(amort, [0, 5], x0, opts);
E4 = zeros(numel(t4), 1);
for n = 1:numel(t4)
    E4(n) = energia_total(x4(n, 1:3)', x4(n, 4:6)', p);
end
fprintf('\n4. Amortiguado: E de %.4f J a %.4f J, max aumento entre pasos = %.1e J\n', ...
    E4(1), E4(end), max(diff(E4)))

figs(end + 1) = figura_clara('Name', 'Respuesta libre amortiguada');
subplot(2, 1, 1)
plot(t4, rad2deg(x4(:, 1:3)), 'LineWidth', 1.2)
grid on
ylabel('q (grados)')
legend('q_1', 'q_2', 'q_3', 'Location', 'best')
title('Respuesta libre con resorte y amortiguador de la Tabla 2')
subplot(2, 1, 2)
plot(t4, E4, 'LineWidth', 1.2)
grid on
xlabel('t (s)')
ylabel('E (J)')
nombres{end + 1} = 'f1_02_respuesta_libre';

%% 5. Movimiento del ensayo dinamico del paper
% q1 de 0 a -43, q2 de 90 a 16, q3 de 0 a -45 grados. El paper no da la
% duracion: se supone una quintica de 2 s.
qi = deg2rad([0; 90; 0]);
qf = deg2rad([-43; 16; -45]);
tf = 2;
t5 = linspace(0, tf, 401);
[qr, qdr, qddr] = quintica(qi, qf, tf, t5);
tau5 = zeros(3, numel(t5));
for n = 1:numel(t5)
    tau5(:, n) = par_motor(qr(:, n), qdr(:, n), qddr(:, n), p);
end

% Ese par, en lazo abierto, entra a la dinamica directa.
tau_ref = @(t) par_ref(t, qi, qf, tf, p);
ida = @(t, x) [x(4:6); aceleracion(x(1:3), x(4:6), tau_ref(t), p)];
[~, x5] = ode45(ida, t5, [qi; zeros(3, 1)], opts);
err5 = max(abs(x5(:, 1:3)' - qr), [], 'all');
fprintf('\n5. Movimiento del paper, 2 s\n')
fprintf('   par inicial = [% .3f % .3f % .3f] N m\n', tau5(:, 1))
fprintf('   par final   = [% .3f % .3f % .3f] N m\n', tau5(:, end))
fprintf('   max |tau|   = [% .3f % .3f % .3f] N m\n', max(abs(tau5), [], 2))
fprintf('   par inverso y vuelta por ode45: max |q - q ref| = %.1e rad\n', err5)

figs(end + 1) = figura_clara('Name', 'Movimiento del paper');
subplot(2, 1, 1)
plot(t5, rad2deg(qr), '--', 'LineWidth', 1.2)
hold on
set(gca, 'ColorOrderIndex', 1)
plot(t5, rad2deg(x5(:, 1:3)'), 'LineWidth', 1)
grid on
ylabel('q (grados)')
legend('q_1 ref', 'q_2 ref', 'q_3 ref', 'q_1', 'q_2', 'q_3', 'Location', 'eastoutside')
title('Ensayo del paper: referencia y simulacion con el par inverso')
subplot(2, 1, 2)
plot(t5, tau5, 'LineWidth', 1.2)
grid on
xlabel('t (s)')
ylabel('\tau (N m)')
legend('\tau_1', '\tau_2', '\tau_3', 'Location', 'eastoutside')
nombres{end + 1} = 'f1_03_movimiento_paper';

xyz = punta_robot(qr, p);
figs(end + 1) = figura_clara('Name', 'Punta en el movimiento del paper');
plot3(xyz(1, :), xyz(2, :), xyz(3, :), 'LineWidth', 1.5)
hold on
plot3(xyz(1, 1), xyz(2, 1), xyz(3, 1), 'ro', 'MarkerFaceColor', 'r')   % rojo: se ve con tema claro y oscuro
plot3(xyz(1, end), xyz(2, end), xyz(3, end), 'gs', 'MarkerFaceColor', 'g')
grid on
axis equal
xlabel('x (m)')
ylabel('y (m)')
zlabel('z (m)')
legend('punta', 'inicio', 'final', 'Location', 'best')
title('Camino de la punta en el ensayo del paper')
view(135, 25)
nombres{end + 1} = 'f1_04_punta_paper';

%% 6. Contraste con el modelo que imprime el paper
% El paper usa dos centros de masa para el mismo eslabon: l + X en M
% (Apendice A) y la punta, l, en G (ec. (22)). Con X de la Tabla 2, l + X
% cae fuera del eslabon. Aqui se comprueba que su algebra es la nuestra
% con esos centros de masa, y cuanto cambia el par.
p_m = p;                                   % centro de masa de la M del paper
p_m.cm2 = [p.l2 + p.cm2(1); 0; 0];
p_m.cm3 = [p.l3 + p.cm3(1); 0; 0];
p_g = p;                                   % centro de masa de la G del paper
p_g.cm2 = [p.l2; 0; 0];
p_g.cm3 = [p.l3; 0; 0];

[Mp0, Gp0] = modelo_paper(q0, p);
[Dm0, ~, ~] = modelo_dinamico(q0, zeros(3, 1), p_m);
[~, ~, Gg0] = modelo_dinamico(q0, zeros(3, 1), p_g);
fprintf('\n6. Contraste con el paper en q = (0.4, 0.7, -0.8) rad\n')
fprintf('   CoM en M del paper: %.3f y %.3f m (eslabones de %.2f y %.2f m)\n', ...
    p_m.cm2(1), p_m.cm3(1), p.l2, p.l3)
fprintf('   max |M paper - forma cerrada con CoM en l + X| = %.1e\n', max(abs(Mp0 - Dm0), [], 'all'))
fprintf('   max |G paper - forma cerrada con CoM en l|     = %.1e\n', max(abs(Gp0 - Gg0)))
fprintf('   diag D: nuestra = [%.4f %.4f %.4f], paper = [%.4f %.4f %.4f] kg m^2\n', diag(D0), diag(Mp0))
fprintf('   G:      nuestra = [%.3f %.3f %.3f], paper = [%.3f %.3f %.3f] N m\n', G0, Gp0)

tau_p = zeros(3, numel(t5));
for n = 1:numel(t5)
    [Mp, Gp] = modelo_paper(qr(:, n), p);
    [~, Cp] = modelo_dinamico(qr(:, n), qdr(:, n), p_m);   % Christoffel sobre la M del paper
    tau_p(:, n) = Mp * qddr(:, n) + Cp * qdr(:, n) + Gp + p.k .* qr(:, n) + p.c .* qdr(:, n);
end
fprintf('   movimiento del paper: max |tau nuestro - tau paper| = [%.3f %.3f %.3f] N m\n', ...
    max(abs(tau5 - tau_p), [], 2))

figs(end + 1) = figura_clara('Name', 'Contraste con el paper');
plot(t5, tau5, 'LineWidth', 1.2)
hold on
set(gca, 'ColorOrderIndex', 1)
plot(t5, tau_p, '--', 'LineWidth', 1.2)
grid on
xlabel('t (s)')
ylabel('\tau (N m)')
legend('\tau_1', '\tau_2', '\tau_3', '\tau_1 paper', '\tau_2 paper', '\tau_3 paper', ...
    'Location', 'eastoutside')
title('Par en el ensayo del paper: modelo propio y modelo impreso')
nombres{end + 1} = 'f1_05_contraste_paper';

%% Exportar figuras
if ~exist('figuras', 'dir')
    mkdir('figuras')
end
for n = 1:numel(figs)
    % Fondo claro para el informe aunque MATLAB use el tema oscuro.
    % theme existe desde R2025a; en versiones anteriores las figuras ya son claras.
    try
        theme(figs(n), 'light');
    catch
    end
    exportgraphics(figs(n), fullfile('figuras', [nombres{n}, '.png']), 'Resolution', 150)
end
fprintf('\nFiguras guardadas en figuras/\n')

%% Funciones locales
function tau = par_ref(t, qi, qf, tf, p)
[q, qd, qdd] = quintica(qi, qf, tf, t);
tau = par_motor(q, qd, qdd, p);
end

function fig = figura_clara(varargin)
% Crea la figura con tema claro (R2025a o posterior) para que se vea igual
% en pantalla y en el PNG, aunque MATLAB Online use el tema oscuro.
% En versiones anteriores theme no existe y las figuras ya son claras.
fig = figure(varargin{:});
try
    theme(fig, 'light');
catch
end
end
