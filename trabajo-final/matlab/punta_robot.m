function xyz = punta_robot(q, p)
%PUNTA_ROBOT Posicion de la punta, ecuaciones (6)-(8) del paper, m. q: 3xN.
r = p.l2 * cos(q(2, :)) + p.l3 * cos(q(2, :) + q(3, :));
xyz = [cos(q(1, :)) .* r;
       sin(q(1, :)) .* r;
       p.l1 + p.l2 * sin(q(2, :)) + p.l3 * sin(q(2, :) + q(3, :))];
end
