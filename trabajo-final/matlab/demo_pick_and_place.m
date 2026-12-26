%% DEMO_PICK_AND_PLACE Animacion en vivo del pick and place: PD + G contra par calculado.
% Correr en la carpeta 'final' junto a las funciones de la fase 1 y la fase 2. Solo MATLAB base.
% Planta nominal con la carga de 0.04 kg (la misma de simular_fase2_control). La pieza reposa
% en A, viaja con la pinza entre t_agarre y t_suelta, y queda donde la pinza la solto.
% Espejo de python/demo.py (que ademas usa la red, solo en Python).
% El PID no lineal en MATLAB esta en simular_fase4_tres_puntos.m.
% Al final siempre guarda el ultimo cuadro en figuras/f3_demo_matlab.png.
% guardar = true escribe ademas demo_pick_and_place.avi (Motion JPEG, funciona en MATLAB Online).
clear; clc; close all

guardar = false;
velocidad = 1;   % 1 = tiempo real; 0.5 = camara lenta
fps = 25;

p = parametros_final();
tarea = tarea_pick_and_place(p);
g = ganancias_control(p, tarea, 40, 1);
res{1} = simular_lazo(@(t, x) ley_pd_g(t, x, tarea, p, g), tarea, p, 1e-3, 5);
res{2} = simular_lazo(@(t, x) ley_par_calculado(t, x, tarea, p, g), tarea, p, 1e-3, 5);
titulos = {'PD + G', 'Par calculado'};

t = res{1}.t;
marcos = unique(arrayfun(@(tt) find(t >= tt, 1), 0:1/fps:t(end)));
ob = tarea.obstaculo;
vx = ob.x([1 2 2 1 1 2 2 1]);
vy = ob.y([1 1 2 2 1 1 2 2]);
vz = [0 0 0 0 1 1 1 1] * ob.z(2);
caras = [1 2 3 4; 5 6 7 8; 1 2 6 5; 2 3 7 6; 3 4 8 7; 4 1 5 8];
i_suelta = find(t >= tarea.t_suelta, 1);

fig = figure('Name', 'Demo pick and place', 'Color', 'w', 'Position', [100 100 1100 520]);
try
    theme(fig, 'light');   % R2025a o posterior: ejes claros aunque MATLAB use el tema oscuro
catch
end
for k = 1:2
    xyz{k} = punta_robot(res{k}.q, p);
    xyz_ref = punta_robot(res{k}.q_ref, p);
    err{k} = 1e3 * vecnorm(xyz{k} - xyz_ref);
    soltada{k} = [xyz{k}(1:2, i_suelta); tarea.xyz.B(3)];  % cae a la altura de B

    ax(k) = subplot(1, 2, k);
    patch('Vertices', [vx(:), vy(:), vz(:)], 'Faces', caras, 'FaceColor', [0.6 0.6 0.6], ...
        'FaceAlpha', 0.35, 'EdgeColor', [0.3 0.3 0.3]);
    hold on
    plot3(xyz_ref(1, :), xyz_ref(2, :), xyz_ref(3, :), 'k--', 'LineWidth', 0.8)
    plot3(tarea.xyz.A(1), tarea.xyz.A(2), tarea.xyz.A(3), 'kx', 'MarkerSize', 10, 'LineWidth', 1.5)
    plot3(tarea.xyz.B(1), tarea.xyz.B(2), tarea.xyz.B(3), 'kx', 'MarkerSize', 10, 'LineWidth', 1.5)
    text(tarea.xyz.A(1), tarea.xyz.A(2), tarea.xyz.A(3) - 0.04, 'A')
    text(tarea.xyz.B(1), tarea.xyz.B(2), tarea.xyz.B(3) - 0.04, 'B')
    brazo(k) = plot3(nan, nan, nan, '-o', 'LineWidth', 4, 'Color', [0.12 0.47 0.71], ...
        'MarkerSize', 5, 'MarkerFaceColor', [0.12 0.47 0.71]);
    traza(k) = plot3(nan, nan, nan, '-', 'Color', [1.0 0.5 0.05], 'LineWidth', 1.2);
    pieza(k) = plot3(nan, nan, nan, 's', 'MarkerSize', 10, 'MarkerFaceColor', 'r', ...
        'MarkerEdgeColor', 'r');
    grid on
    axis([-0.05 0.5 -0.3 0.3 0 0.45])
    daspect([1 1 1])
    view(-60, 22)
    xlabel('x (m)'), ylabel('y (m)'), zlabel('z (m)')
    rotulo(k) = title(titulos{k});
end

if guardar
    video = VideoWriter('demo_pick_and_place.avi', 'Motion JPEG AVI');
    video.FrameRate = fps;
    open(video)
end
for n = marcos
    tic
    for k = 1:2
        pos = posiciones_robot(res{k}.q(:, n), p);
        set(brazo(k), 'XData', pos(1, :), 'YData', pos(2, :), 'ZData', pos(3, :))
        set(traza(k), 'XData', xyz{k}(1, 1:10:n), 'YData', xyz{k}(2, 1:10:n), ...
            'ZData', xyz{k}(3, 1:10:n))
        if t(n) < tarea.t_agarre
            pz = tarea.xyz.A;
        elseif t(n) < tarea.t_suelta
            pz = xyz{k}(:, n);
        else
            pz = soltada{k};
        end
        set(pieza(k), 'XData', pz(1), 'YData', pz(2), 'ZData', pz(3))
        set(rotulo(k), 'String', sprintf('%s   t = %.2f s   error = %.1f mm', ...
            titulos{k}, t(n), err{k}(n)))
    end
    drawnow
    if guardar
        writeVideo(video, getframe(fig));
    else
        pause(max(0, 1 / (fps * velocidad) - toc))
    end
end
if guardar
    close(video)
    fprintf('Video guardado en demo_pick_and_place.avi\n')
end

% El ultimo cuadro (pieza ya soltada) se guarda siempre, como las figuras de las fases 1 y 2.
if ~exist('figuras', 'dir')
    mkdir('figuras')
end
exportgraphics(fig, fullfile('figuras', 'f3_demo_matlab.png'), 'Resolution', 150)
fprintf('Figura guardada en figuras/f3_demo_matlab.png\n')
for k = 1:2
    fprintf('%-14s pieza a %.1f mm de B\n', titulos{k}, 1e3 * norm(soltada{k}(1:2) - tarea.xyz.B(1:2)));
end

%% Funciones locales
function pos = posiciones_robot(q, p)
% Base, hombro, codo y punta (3x4), con la misma geometria que punta_robot.
r2 = p.l2 * cos(q(2));
pos = [[0; 0; 0], [0; 0; p.l1], [cos(q(1)) * r2; sin(q(1)) * r2; p.l1 + p.l2 * sin(q(2))], ...
       punta_robot(q, p)];
end

function g = ganancias_control(p, tarea, wn, zeta)
% Igual que en simular_fase2_control (espejo de control.ganancias).
D = modelo_dinamico(tarea.puntos(:, 1), zeros(3, 1), p);
d = diag(D);
g.wn = wn;
g.zeta = zeta;
g.kp_pd = wn^2 * d;
g.kd_pd = 2 * zeta * wn * d;
g.kp_ct = wn^2 * ones(3, 1);
g.kd_ct = 2 * zeta * wn * ones(3, 1);
end
