ONES = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten',
        'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen',
        'Eighteen', 'Nineteen']
TENS = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']


def _two_digit_word(num):
    if num < 20:
        return ONES[num]
    tens, ones = divmod(num, 10)
    if ones:
        return f'{TENS[tens]} {ONES[ones]}'
    return TENS[tens]


def _three_digit_word(num):
    hundreds, remainder = divmod(num, 100)
    if hundreds and remainder:
        return f'{ONES[hundreds]} Hundred { _two_digit_word(remainder)}'
    if hundreds:
        return f'{ONES[hundreds]} Hundred'
    return _two_digit_word(remainder)


def amount_to_words(value):
    if value is None:
        return ''
    number = round(float(value or 0), 2)
    integer_part = int(number)
    fraction_part = int(round((number - integer_part) * 100))

    if integer_part == 0:
        words = 'Zero Rupees'
    else:
        words = _format_indian_number(integer_part) + ' Rupees'

    if fraction_part:
        words += ' and ' + _format_indian_number(fraction_part) + ' Paise'
    words += ' only'
    return words


def _format_indian_number(number):
    parts = []
    crores, number = divmod(number, 10000000)
    lakhs, number = divmod(number, 100000)
    thousands, number = divmod(number, 1000)
    hundreds = number

    if crores:
        parts.append(_three_digit_word(crores) + ' Crore')
    if lakhs:
        parts.append(_three_digit_word(lakhs) + ' Lakh')
    if thousands:
        parts.append(_three_digit_word(thousands) + ' Thousand')
    if hundreds:
        parts.append(_three_digit_word(hundreds))

    return ' '.join(part for part in parts if part)
