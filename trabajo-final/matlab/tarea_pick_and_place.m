function tarea = tarea_pick_and_place(p)
%TAREA_PICK_AND_PLACE Tarea fija: home, sobreA, A, sobreA, sobreB, B, sobreB, home.
% Puntos articulares por inversa_geometrica(codo = -1, cintura = 1). puntos es 3x8.
% Espejo de control.tarea_pick_and_place.
tarea.xyz.home = [0.24; 0; 0.33];
tarea.xyz.sobreA = [0.32; 0.18; 0.22];
tarea.xyz.A = [0.32; 0.18; 0.06];
tarea.xyz.sobreB = [0.32; -0.18; 0.22];
tarea.xyz.B = [0.32; -0.18; 0.06];

q_home = deg2rad([0; 90; -90]);
q_sA = inversa_geometrica(tarea.xyz.sobreA, p, -1, 1);
q_A = inversa_geometrica(tarea.xyz.A, p, -1, 1);
q_sB = inversa_geometrica(tarea.xyz.sobreB, p, -1, 1);
q_B = inversa_geometrica(tarea.xyz.B, p, -1, 1);
tarea.puntos = [q_home, q_sA, q_A, q_sA, q_sB, q_B, q_sB, q_home];

tarea.duraciones = [1.5, 1, 1, 1.5, 1, 1, 1.5];
tarea.t_tramos = [0, cumsum(tarea.duraciones)];
tarea.tf = tarea.t_tramos(end);
tarea.t_agarre = 2.5;
tarea.t_suelta = 6.0;
tarea.masa_carga = 0.04;
tarea.obstaculo.x = [0.2, 0.45];
tarea.obstaculo.y = [-0.05, 0.05];
tarea.obstaculo.z = [-Inf, 0.15];
end
