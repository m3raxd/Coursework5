// Обратный отсчёт от положительного числа.
begin
    integer n;
    read(n);
    repeat
        write(n);
        n := n - 1;
    until n < 1;
end
