%% SIMULAR_FASE2_CONTROL Fase 2: PD + gravedad y par calculado en el pick and place.
% Correr desde trabajo-final/matlab (junto a las funciones de la Fase 1). Solo MATLAB base.
% Planta: modelo nominal + carga de 0.04 kg entre t_agarre y t_suelta. Los controladores
% usan el modelo nominal sin carga. Lazo digital a 1 kHz, RK4, |tau| <= 5 N m.
% La tabla impresa debe coincidir con python/fase2_control.py (python/resultados/control.json).
clear; clc; close all

p = parametros_final();
tarea = tarea_pick_and_place(p);
g = ganancias_control(p, tarea, 40, 1);  % wn = 40 rad/s: ver control.ganancias (criterio de 5 mm)
tau_max = 5;

ley_pd = @(t, x) ley_pd_g(t, x, tarea, p, g);
ley_ct = @(t, x) ley_par_calculado(t, x, tarea, p, g);
res_pd = simular_lazo(ley_pd, tarea, p, 1e-3, tau_max);
res_ct = simular_lazo(ley_ct, tarea, p, 1e-3, tau_max);
m_pd = metricas_control(res_pd, tarea, p, tau_max);
m_ct = metricas_control(res_ct, tarea, p, tau_max);

%% Tabla de metricas (mismos formatos que fase2_control.py)
fprintf('%-34s %14s %14s\n', 'Metrica', 'PD + G', 'Par calculado');
fprintf('%-34s %14.4f %14.4f\n', 'RMSE error articular (deg)', m_pd.rmse_q_deg, m_ct.rmse_q_deg);
fprintf('%-34s %14.4f %14.4f\n', 'Max error articular (deg)', m_pd.max_q_deg, m_ct.max_q_deg);
fprintf('%-34s %14.4f %14.4f\n', 'RMSE error punta (mm)', m_pd.rmse_punta_mm, m_ct.rmse_punta_mm);
fprintf('%-34s %14.4f %14.4f\n', 'Max error punta (mm)', m_pd.max_punta_mm, m_ct.max_punta_mm);
fprintf('%-34s %14.4f %14.4f\n', 'Error punta al soltar (mm)', m_pd.error_suelta_mm, m_ct.error_suelta_mm);
for i = 1:3
    fprintf('%-34s %14.4f %14.4f\n', sprintf('Max |tau%d| (N m)', i), m_pd.max_tau(i), m_ct.max_tau(i));
end
fprintf('%-34s %14.4f %14.4f\n', 'Tiempo saturado (%)', 100 * m_pd.frac_saturacion, 100 * m_ct.frac_saturacion);
fprintf('%-34s %14.4f %14.4f\n', 'Energia (J)', m_pd.energia_J, m_ct.energia_J);

%% Figuras
t = res_pd.t;
col_pd = [0.85 0.33 0.10];
col_ct = [0.00 0.45 0.74];
figs = gobjects(0, 1);   % objetos figura (con [] quedarian como double)
nombres = {};

figs(end + 1) = figura_clara('Name', 'Error articular');
for i = 1:3
    subplot(3, 1, i)
    plot(t, rad2deg(res_pd.q(i, :) - res_pd.q_ref(i, :)), 'Color', col_pd, 'LineWidth', 1.2)
    hold on
    plot(t, rad2deg(res_ct.q(i, :) - res_ct.q_ref(i, :)), 'Color', col_ct, 'LineWidth', 1.2)
    grid on
    ylabel(sprintf('e_%d (deg)', i))
    if i == 1
        title('Error articular (q - q_d)')
        legend('PD + G', 'Par calculado', 'Location', 'best')
    end
end
xlabel('t (s)')
nombres{end + 1} = 'f2_01_error_articular';

% Contorno de la caja del obstaculo (z desde 0 hasta su altura)
ob = tarea.obstaculo;
vx = ob.x([1 2 2 1 1 2 2 1]);
vy = ob.y([1 1 2 2 1 1 2 2]);
vz = [0 0 0 0 1 1 1 1] * ob.z(2);
caras = [1 2 3 4; 5 6 7 8; 1 2 6 5; 2 3 7 6; 3 4 8 7; 4 1 5 8];
xyz_ref = punta_robot(res_pd.q_ref, p);
xyz_pd = punta_robot(res_pd.q, p);
xyz_ct = punta_robot(res_ct.q, p);
wp = punta_robot(tarea.puntos, p);

figs(end + 1) = figura_clara('Name', 'Trayectoria de la punta');
patch('Vertices', [vx(:), vy(:), vz(:)], 'Faces', caras, 'FaceColor', [0.5 0.5 0.5], ...
    'FaceAlpha', 0.3, 'EdgeColor', [0.3 0.3 0.3]);
hold on
plot3(xyz_ref(1, :), xyz_ref(2, :), xyz_ref(3, :), 'k--', 'LineWidth', 1.2)
plot3(xyz_pd(1, :), xyz_pd(2, :), xyz_pd(3, :), 'Color', col_pd, 'LineWidth', 1.2)
plot3(xyz_ct(1, :), xyz_ct(2, :), xyz_ct(3, :), 'Color', col_ct, 'LineWidth', 1.2)
plot3(wp(1, :), wp(2, :), wp(3, :), 'ks', 'MarkerFaceColor', 'k')
plot3(xyz_ref(1, 1), xyz_ref(2, 1), xyz_ref(3, 1), 'ro', 'MarkerFaceColor', 'r', 'MarkerSize', 8)
grid on
axis equal
view(35, 25)
xlabel('x (m)'), ylabel('y (m)'), zlabel('z (m)')
legend('Obstaculo', 'Referencia', 'PD + G', 'Par calculado', 'Puntos de paso', 'Inicio', 'Location', 'best')
title('Trayectoria de la punta en el pick and place')
nombres{end + 1} = 'f2_02_punta_3d';

figs(end + 1) = figura_clara('Name', 'Par');
for i = 1:3
    subplot(3, 1, i)
    plot(t, res_pd.tau(i, :), 'Color', col_pd, 'LineWidth', 1.2)
    hold on
    plot(t, res_ct.tau(i, :), 'Color', col_ct, 'LineWidth', 1.2)
    yline(tau_max, 'k--')
    yline(-tau_max, 'k--')
    grid on
    ylabel(sprintf('\\tau_%d (N m)', i))
    if i == 1
        title('Par aplicado (saturado en \pm\tau_{max})')
        legend('PD + G', 'Par calculado', 'Location', 'best')
    end
end
xlabel('t (s)')
nombres{end + 1} = 'f2_03_par';

figs(end + 1) = figura_clara('Name', 'Error de la punta');
ep_pd = 1e3 * sqrt(sum((xyz_pd - xyz_ref).^2, 1));
ep_ct = 1e3 * sqrt(sum((xyz_ct - xyz_ref).^2, 1));
plot(t, ep_pd, 'Color', col_pd, 'LineWidth', 1.2)
hold on
plot(t, ep_ct, 'Color', col_ct, 'LineWidth', 1.2)
xline(tarea.t_agarre, 'k:')
xline(tarea.t_suelta, 'k:')
grid on
xlabel('t (s)')
ylabel('|e punta| (mm)')
legend('PD + G', 'Par calculado', 't agarre y t suelta', 'Location', 'best')
title('Error de la punta (la carga actua entre las lineas verticales)')
nombres{end + 1} = 'f2_04_error_punta';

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
function g = ganancias_control(p, tarea, wn, zeta)
% Espejo de control.ganancias. PD+G: Kp = wn^2 diag(D(q_home)), Kd = 2 zeta wn diag(D(q_home)).
% Par calculado: la inercia se cancela con D(q), por eso Kp = wn^2 I y Kd = 2 zeta wn I.
D = modelo_dinamico(tarea.puntos(:, 1), zeros(3, 1), p);
d = diag(D);
g.wn = wn;
g.zeta = zeta;
g.kp_pd = wn^2 * d;
g.kd_pd = 2 * zeta * wn * d;
g.kp_ct = wn^2 * ones(3, 1);
g.kd_ct = 2 * zeta * wn * ones(3, 1);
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
