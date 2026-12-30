function tarea = tarea_tres_puntos(p)
%TAREA_TRES_PUNTOS Recorrido A -> B -> C con dos viajes de la pieza. puntos es 3x12.
% home, sobreA, A (agarra), sobreA, sobreB, B (suelta, espera 0.5 s y vuelve a agarrar),
% sobreB, sobreC, C (suelta), sobreC, home. Espejo de control.tarea_tres_puntos.
% cargas: una fila [agarre, suelta) por viaje; destinos: donde deja la pieza en cada uno.
tarea = tarea_pick_and_place(p);
tarea.xyz.sobreC = [0.12; -0.32; 0.22];
tarea.xyz.C = [0.12; -0.32; 0.06];
q_sC = inversa_geometrica(tarea.xyz.sobreC, p, -1, 1);
q_C = inversa_geometrica(tarea.xyz.C, p, -1, 1);
ab = tarea.puntos;   % home, sobreA, A, sobreA, sobreB, B, sobreB, home
tarea.puntos = [ab(:, 1:6), ab(:, 6), ab(:, 5), q_sC, q_C, q_sC, ab(:, 1)];

tarea.duraciones = [1.5, 1, 1, 1.5, 1, 0.5, 1, 1.5, 1, 1, 2];
tarea.t_tramos = [0, cumsum(tarea.duraciones)];
tarea.tf = tarea.t_tramos(end);
tarea.cargas = [2.5, 6.0; 6.5, 10.0];
tarea.destinos = {'B', 'C'};
tarea.t_agarre = tarea.cargas(1, 1);
tarea.t_suelta = tarea.cargas(end, 2);
end
