function pc = con_carga(p, masa)
%CON_CARGA Parametros con una masa puntual en la punta fusionada al eslabon 3.
% m3' = m3 + mc; X3' = (m3 X3 + mc l3) / m3'; Steiner en yy y zz de I3.
% No modifica p. Espejo de control.con_carga en python/control.py.
m3 = p.m3;  x3 = p.cm3(1);
m3n = m3 + masa;
x3n = (m3 * x3 + masa * p.l3) / m3n;
steiner = m3 * (x3 - x3n)^2 + masa * (p.l3 - x3n)^2;
pc = p;   % copia: conserva campos extra
pc.m3 = m3n;
pc.cm3 = [x3n; p.cm3(2); p.cm3(3)];
pc.I3 = p.I3 + diag([0, steiner, steiner]);
end
