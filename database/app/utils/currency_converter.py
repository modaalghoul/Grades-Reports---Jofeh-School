from decimal import Decimal, ROUND_HALF_UP

from app.utils.tafqeet import Tafqit

class JordanCurrencyConverter:
    def __init__(self):
        self.tafqit = Tafqit()
        # Define currency names in their various forms [singular, dual, plural, accusative]
        self.dinar_forms = ["دينار", "ديناران", "دنانير", "ديناراً"]
        self.qirsh_forms = ["قرش", "قرشان", "قروش", "قرشاً"]
        self.fils_forms = ["فلس", "فلسان", "فلوس", "فلساً"]
        
    def convert_to_words(self, amount, use_fils=None):
        """
        Convert a decimal number to Arabic words for Jordanian currency.
        amount: number (can be int, float, or string)
        use_fils: bool or None - if True forces fils (3 decimals), if False forces qirsh (2 decimals),
                 if None auto-detects based on decimal places
        returns: string representing the amount in Arabic words
        """
        # Convert to Decimal and determine precision
        try:
            amount_str = str(amount)
            decimal_places = len(amount_str.split('.')[-1]) if '.' in amount_str else 0
            
            # Determine whether to use fils based on parameter or auto-detect
            should_use_fils = use_fils if use_fils is not None else (decimal_places > 2)
            
            if not should_use_fils:
                # Handle as qirsh (2 decimal places)
                decimal_amount = Decimal(amount_str).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                fraction = int((decimal_amount % 1) * 100)
                fraction_forms = self.qirsh_forms
            else:
                # Handle as fils (3 decimal places)
                decimal_amount = Decimal(amount_str).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
                fraction = int((decimal_amount % 1) * 1000)
                fraction_forms = self.fils_forms
        except:
            raise ValueError("Invalid amount")

        # Split into dinars and fractional part
        dinars = int(decimal_amount)

        # Handle zero dinar case
        dinar_words = ""
        if dinars > 0:
            dinar_words = self.tafqit.convert(dinars, 
                                            subject=self.dinar_forms,
                                            text_to_follow=True)

        # Convert fractional part if exists
        if fraction > 0:
            fraction_words = self.tafqit.convert(fraction, 
                                               subject=fraction_forms,
                                               text_to_follow=True)
            
            if dinars > 0:
                result = f"{dinar_words} و{fraction_words}"
            else:
                result = fraction_words
        else:
            if dinars > 0:
                result = dinar_words
            else:
                result = "صفر دينار"
                return result

        # Add the suffix "فقط لاغير"
        result += " فقط لاغير"

        return result



# converter = JordanCurrencyConverter()

# # Auto-detect based on decimal places (original behavior)
# print(converter.convert_to_words("0.250"))  # Will use fils
