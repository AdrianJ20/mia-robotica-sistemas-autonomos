function ley = ley_par_calculado_pid(tarea, p_modelo, g, dt, tau_max)
%LEY_PAR_CALCULADO_PID PID no lineal: par calculado con accion integral. Devuelve ley(t, x).
%   tau = par_motor(q, qd, qdd_d + Kd ed + Kp e + Ki int(e))
% Con el modelo exacto el error cumple (s + wn)^3 = 0: sin sobrepico. Anti-windup: no integra
% en los pasos en que el par satura. La integral vive dentro de la ley, asi que hay que crear
% una ley nueva por simulacion. Espejo de control.ley_par_calculado_pid.
if nargin < 4 || isempty(dt), dt = 1e-3; end
if nargin < 5 || isempty(tau_max), tau_max = 5; end
integral_e = zeros(3, 1);
ley = @paso;

    function tau = paso(t, x)
        q = x(1:3);
        qd = x(4:6);
        [qr, qdr, qddr] = referencia_tarea(t, tarea);
        e = qr - q;
        a = qddr + g.kd_pid .* (qdr - qd) + g.kp_pid .* e + g.ki_pid .* integral_e;
        tau = par_motor(q, qd, a, p_modelo);
        if all(abs(tau) < tau_max)
            integral_e = integral_e + e * dt;
        end
    end
end
