// Сумма чисел от 1 до положительного n.
begin
    integer n, i, total;
    read(n);
    i := 1;
    total := 0;
    repeat
        total := total + i;
        i := i + 1;
    until i > n;
    write(total);
end
