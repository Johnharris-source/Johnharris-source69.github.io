function generatePassword(length = 16, useUpper = true, useLower = true,
                          useDigits = true, useSymbols = false) {
    let pool = '';
    if (useUpper)   pool += 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    if (useLower)   pool += 'abcdefghijklmnopqrstuvwxyz';
    if (useDigits)  pool += '0123456789';
    if (useSymbols) pool += '!@#$%^&*()-_=+[]{}|;:,.<>?';

    if (!pool) throw new Error('Выберите хотя бы один тип символов');

    const arr = new Uint32Array(length);
    crypto.getRandomValues(arr);
    return Array.from(arr).map(n => pool[n % pool.length]).join('');
}

console.log(generatePassword(20, true, true, true, true));