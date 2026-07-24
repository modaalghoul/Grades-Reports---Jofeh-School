class Tafqit:
    def __init__(self):
        # Constants and lookup tables
        self.TABLE_SCALES = ["", "ألف", "مليون", "مليار", "ترليون", "كوادرليون", "كوينتليون", "سكستليون"]
        self.TABLE_SCALES_P = ["", "آلاف", "ملايين", "مليارات"]
        self.TABLE_MALE = ["", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة"]
        self.TABLE_FEMALE = ["", "واحدة", "اثنتان", "ثلاث", "أربع", "خمس", "ست", "سبع", "ثمان", "تسع", "عشر"]



    def convert(self, num_in=0, **options):
        # Convert number input to float, handling string input
        try:
            if isinstance(num_in, str):
            # Remove any whitespace and handle Arabic numerals
                num_in = num_in.strip().translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
                num_in = float(num_in)
        except (ValueError, TypeError, AttributeError):
            return ""

        # Check for valid number range and convert to integer if whole number
        try:
            if num_in.is_integer():
                num_in = int(num_in)
            if num_in < 0 or num_in > 999999999999999:
                return "صفر"
        except (ValueError, TypeError, AttributeError):
            return "صفر"

        # Default options
        feminine = options.get('feminine', True)
        comma = options.get('comma', False)
        split_hundred = options.get('split_hundred', False)
        miah = options.get('miah', False)
        billions = options.get('billions', False)
        text_to_follow = options.get('text_to_follow', False)
        ag = options.get('ag', False)  # Accusative/Genitive case
        subject = options.get('subject', None)
        legal = options.get('legal', False)

        if num_in == 0:
            return "صفر"

        # Constants based on options
        self.is_ag = ag
        self.sp_wa = " و"
        self.tanween_letter = "اً"
        self.ahad = "أحد"
        self.ehda = "إحدى"
        
        # Setup AG-dependent constants
        self.taa = "تي" if ag else "تا"
        self.taan = "تين" if ag else "تان"
        self.aa = "ي" if ag else "ا"
        self.aan = "ين" if ag else "ان"
        self.ethna = "اثني" if ag else "اثنا"
        self.ethnata = "اثنتي" if ag else "اثنتا"
        self.ethnan = "اثنين" if ag else "اثنان"
        self.ethnatan = "اثنتين" if ag else "اثنتان"
        self.woon = "ين" if ag else "ون"

        # Convert input to string and handle Arabic-Indic numbers
        num_str = str(num_in)
        arabic_indic_map = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
        num_str = num_str.translate(arabic_indic_map)

        # Setup working variables
        self.miah = "مئة" if miah else "مائة"
        self.table_units = self.TABLE_MALE.copy()
        self.table_11_19 = self.TABLE_MALE.copy()
        self.table_11_19[0] = self.TABLE_FEMALE[10]
        self.table_11_19[1] = self.ahad
        self.table_11_19[2] = self.ethna
        self.table_units[2] = self.ethnan

        # Pad number string for triplets
        num_str = '0' * (len(num_str) * 2 % 3) + num_str
        num_len = len(num_str)
        number_in_words = []

        # Process each triplet
        for digit_pos in range(num_len, 0, -3):
            triplet = int(num_str[num_len - digit_pos:num_len - digit_pos + 3])
            is_last_eff_triplet = not int(num_str[num_len - digit_pos + 3:] if num_len - digit_pos + 3 < num_len else '0')
            
            if triplet:
                scale_pos = digit_pos // 3 - 1
                scale = self.TABLE_SCALES[scale_pos]
                scale_plural = (self.TABLE_SCALES_P[scale_pos] if scale_pos < 4 
                              else self.TABLE_SCALES[scale_pos] + "ات")
                
                if billions and scale_pos == 3:
                    scale, scale_plural = "بليون", "بلايين"

                triplet_words = self._one_triplet_to_words(
                    triplet, scale, scale_plural, is_last_eff_triplet,
                    feminine and not scale, text_to_follow, legal,
                    split_hundred, subject  # Added these parameters
                )
                
                number_in_words.append(triplet_words)
                if not is_last_eff_triplet:
                    number_in_words.append("،" if comma else "")
                    number_in_words.append(self.sp_wa)

        # Handle subject if provided
        subject_name = ""
        if subject and isinstance(subject, list) and len(subject) == 4:
            space = "" if not is_last_eff_triplet else " "
            triplet_last_two = triplet % 100
            
            if triplet_last_two > 10:
                subject_name = space + subject[3]
            elif triplet_last_two > 2:
                subject_name = space + subject[2]
            elif triplet_last_two > 0:
                subject_name = f"{subject[triplet_last_two-1]} {self.table_units[triplet_last_two]}"
            else:
                subject_name = space + subject[0]

        return "".join(number_in_words) + subject_name

    def _one_triplet_to_words(self, triplet, scale, scale_plural, is_last_eff_triplet, 
                             feminine, text_to_follow, legal, split_hundred, subject):
        num_99 = triplet % 100
        num_100 = triplet // 100
        num_unit = num_99 % 10
        num_tens = num_99 // 10
        word_100 = ""
        word_99 = ""

        # Handle feminine option
        if feminine:
            self.table_units = self.TABLE_FEMALE.copy()
            self.table_11_19 = self.TABLE_FEMALE.copy()
            self.table_11_19[0] = self.TABLE_MALE[10]
            self.table_11_19[1] = self.ehda
            self.table_11_19[2] = self.ethnata
            self.table_units[2] = self.ethnatan
            if num_99 > 19:
                self.table_units[1] = self.ehda

        # Process hundreds
        if num_100:
            if num_100 > 2:
                word_100 = self.TABLE_FEMALE[num_100] + (" " if split_hundred else "") + self.miah
            elif num_100 == 1:
                word_100 = self.miah
            else:
                word_100 = self.miah[:-1] + (self.taa if num_99 == 0 else self.taan)

        # Process tens and units
        if num_99 > 19:
            word_99 = (self.table_units[num_unit] + (self.sp_wa if num_unit else "") +
                      ("عشر" if num_tens == 2 else self.TABLE_FEMALE[num_tens]) + self.woon)
        elif num_99 > 10:
            word_99 = f"{self.table_11_19[num_99-10]} {self.table_11_19[0]}"
        elif num_99 > 2 or not num_99 or subject is None:
            word_99 = self.table_units[num_99]

        # Combine words with special handling for numbers like 101000
        if scale == "ألف" and word_100:
            words_999 = f"{word_100} {scale}"
            if word_99:
                words_999 += f"{self.sp_wa}{word_99}"
        else:
            words_999 = word_100 + (self.sp_wa if num_100 and num_99 else "") + word_99

        # Add scale if applicable
        if scale and not (scale == "ألف" and word_100):  # Skip adding scale if already added
            legal_txt = f" {scale}" if legal and num_99 < 3 else ""
            word_100_wa = f"{word_100}{legal_txt}{self.sp_wa if num_100 else ''}{scale}"

            if num_99 > 2:
                words_999 += " " + (
                    scale + ("" if is_last_eff_triplet and text_to_follow else self.tanween_letter)
                    if num_99 > 10 else scale_plural
                )
            else:
                if not num_99:
                    words_999 += f" {scale}"
                elif num_99 == 1:
                    words_999 = word_100_wa
                else:
                    words_999 = word_100_wa + (self.aa if is_last_eff_triplet and text_to_follow else self.aan)

        return words_999

# Example usage:
# tafqit = Tafqit()
# result = tafqit.convert(65, feminine=True, comma=True)
# print(result)  