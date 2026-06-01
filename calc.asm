 ; ============================================================
;  calc.asm — Калькулятор, NASM x86-64 Linux
;  Сборка: nasm -f elf64 calc.asm -o calc.o && ld calc.o -o calc
; ============================================================

section .data
    msg_a       db  "Первое число:  "
    msg_a_len   equ $ - msg_a

    msg_op      db  "Операция (+ - * /): "
    msg_op_len  equ $ - msg_op

    msg_b       db  "Второе число:  "
    msg_b_len   equ $ - msg_b

    msg_eq      db  "= "
    msg_eq_len  equ $ - msg_eq

    msg_divz    db  "Ошибка: деление на ноль!", 10
    msg_divz_len equ $ - msg_divz

    msg_badop   db  "Неизвестная операция.", 10
    msg_badop_len equ $ - msg_badop

    newline     db  10

section .bss
    buf_a   resb 32
    buf_op  resb 4
    buf_b   resb 32
    buf_out resb 32
    byte1   resb 1          ; для побайтового чтения

section .text
global _start

; ──────────────────────────────────────────────────────────
;  readline(rdi=buf, rsi=maxlen) → rax=длина (без \n)
;  Читает по одному байту до \n или EOF
; ──────────────────────────────────────────────────────────
readline:
    push rbx
    push r8
    mov  rbx, rdi           ; rbx = указатель записи
    xor  r8, r8             ; r8  = счётчик
.rl_loop:
    cmp  r8, rsi
    jge  .rl_done
    ; read(0, byte1, 1)
    mov  rax, 0
    mov  rdi, 0
    mov  rdx, 1
    push rsi
    mov  rsi, byte1
    syscall
    pop  rsi
    test rax, rax
    jle  .rl_done           ; EOF
    movzx eax, byte [byte1]
    cmp  al, 10             ; \n ?
    je   .rl_done
    mov  [rbx + r8], al
    inc  r8
    jmp  .rl_loop
.rl_done:
    mov  byte [rbx + r8], 0
    mov  rax, r8
    pop  r8
    pop  rbx
    ret

; ──────────────────────────────────────────────────────────
;  write_str(rsi=ptr, rdx=len)
; ──────────────────────────────────────────────────────────
write_str:
    mov  rax, 1
    mov  rdi, 1
    syscall
    ret

; ──────────────────────────────────────────────────────────
;  parse_int(rsi=строка) → rax
; ──────────────────────────────────────────────────────────
parse_int:
    xor  rax, rax
    xor  rcx, rcx
    cmp  byte [rsi], '-'
    jne  pi_loop
    inc  rsi
    mov  rcx, 1
pi_loop:
    movzx rdx, byte [rsi]
    cmp  rdx, '0'
    jl   pi_done
    cmp  rdx, '9'
    jg   pi_done
    sub  rdx, '0'
    imul rax, 10
    add  rax, rdx
    inc  rsi
    jmp  pi_loop
pi_done:
    test rcx, rcx
    jz   pi_ret
    neg  rax
pi_ret:
    ret

; ──────────────────────────────────────────────────────────
;  print_int(rax) — вывести знаковое целое в stdout
; ──────────────────────────────────────────────────────────
print_int:
    lea  rdi, [buf_out + 31]
    mov  byte [rdi], 0
    dec  rdi

    xor  r15, r15
    test rax, rax
    jns  pint_pos
    neg  rax
    mov  r15, 1
pint_pos:
    test rax, rax
    jnz  pint_digits
    mov  byte [rdi], '0'
    dec  rdi
    jmp  pint_sign
pint_digits:
    test rax, rax
    jz   pint_sign
    xor  rdx, rdx
    mov  rcx, 10
    div  rcx
    add  dl, '0'
    mov  [rdi], dl
    dec  rdi
    jmp  pint_digits
pint_sign:
    test r15, r15
    jz   pint_out
    mov  byte [rdi], '-'
    dec  rdi
pint_out:
    inc  rdi
    lea  rdx, [buf_out + 31]
    sub  rdx, rdi
    mov  rsi, rdi
    mov  rdi, 1
    mov  rax, 1
    syscall
    ret

; ──────────────────────────────────────────────────────────
_start:
    ; --- A ---
    mov  rsi, msg_a
    mov  rdx, msg_a_len
    call write_str

    mov  rdi, buf_a
    mov  rsi, 31
    call readline

    mov  rsi, buf_a
    call parse_int
    mov  r12, rax           ; r12 = A

    ; --- оператор ---
    mov  rsi, msg_op
    mov  rdx, msg_op_len
    call write_str

    mov  rdi, buf_op
    mov  rsi, 3
    call readline
    movzx r13, byte [buf_op]  ; r13b = символ операции

    ; --- B ---
    mov  rsi, msg_b
    mov  rdx, msg_b_len
    call write_str

    mov  rdi, buf_b
    mov  rsi, 31
    call readline

    mov  rsi, buf_b
    call parse_int
    mov  r14, rax           ; r14 = B

    ; --- вычисление ---
    cmp  r13b, '+'
    je   do_add
    cmp  r13b, '-'
    je   do_sub
    cmp  r13b, '*'
    je   do_mul
    cmp  r13b, '/'
    je   do_div

    mov  rsi, msg_badop
    mov  rdx, msg_badop_len
    call write_str
    jmp  exit_ok

do_add:
    mov  rax, r12
    add  rax, r14
    jmp  show_result

do_sub:
    mov  rax, r12
    sub  rax, r14
    jmp  show_result

do_mul:
    mov  rax, r12
    imul rax, r14
    jmp  show_result

do_div:
    test r14, r14
    jz   err_div_zero
    mov  rax, r12
    cqo
    idiv r14
    jmp  show_result

err_div_zero:
    mov  rsi, msg_divz
    mov  rdx, msg_divz_len
    call write_str
    jmp  exit_ok

show_result:
    push rax
    mov  rsi, msg_eq
    mov  rdx, msg_eq_len
    call write_str
    pop  rax
    call print_int
    mov  rax, 1
    mov  rdi, 1
    mov  rsi, newline
    mov  rdx, 1
    syscall

exit_ok:
    mov  rax, 60
    xor  rdi, rdi
    syscall