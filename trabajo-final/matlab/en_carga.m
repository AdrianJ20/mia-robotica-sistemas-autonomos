function si = en_carga(t, tarea)
%EN_CARGA true si la pinza lleva la pieza en el instante t.
% tarea.cargas: una fila [agarre, suelta) por viaje; sin ese campo hay un solo viaje entre
% t_agarre y t_suelta. Espejo de control.en_carga.
if isfield(tarea, 'cargas')
    cargas = tarea.cargas;
else
    cargas = [tarea.t_agarre, tarea.t_suelta];
end
si = any(cargas(:, 1) <= t & t < cargas(:, 2));
end
