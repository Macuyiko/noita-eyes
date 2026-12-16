import sys

#005B3048  |.  8D45 B4                LEA EAX,[LOCAL.19]
#005B304B  |.  C745 B4 5C503456       MOV DWORD PTR SS:[LOCAL.19],5634505C
#005B3052  |.  50                     PUSH EAX                                                                                               ; /Arg1 => OFFSET LOCAL.19
#005B3053  |.  8D4D A8                LEA ECX,[LOCAL.22]                                                                                     ; |
#005B3056  |.  C745 B8 7486F6AC       MOV DWORD PTR SS:[LOCAL.18],ACF68674                                                                   ; |
#005B305D  |.  E8 EE292100            CALL 007C5A50                                                                                          ; \noita.007C5A50
#005B3062  |.  8D45 B4                LEA EAX,[LOCAL.19]
#005B3065  |.  C745 B4 76C09A2C       MOV DWORD PTR SS:[LOCAL.19],2C9AC076
#005B306C  |.  50                     PUSH EAX                                                                                               ; /Arg1 => OFFSET LOCAL.19
#005B306D  |.  8D4D A8                LEA ECX,[LOCAL.22]                                                                                     ; |
#005B3070  |.  C745 B8 46231E98       MOV DWORD PTR SS:[LOCAL.18],981E2346                                                                   ; |
#005B3077  |.  E8 D4292100            CALL 007C5A50                                                                                          ; \noita.007C5A50
#005B307C  |.  8D45 B4                LEA EAX,[LOCAL.19]
#005B307F  |.  C745 B4 1F4A472E       MOV DWORD PTR SS:[LOCAL.19],2E474A1F
#005B3086  |.  50                     PUSH EAX                                                                                               ; /Arg1 => OFFSET LOCAL.19
#005B3087  |.  8D4D A8                LEA ECX,[LOCAL.22]                                                                                     ; |
#005B308A  |.  C745 B8 738A8429       MOV DWORD PTR SS:[LOCAL.18],29848A73                                                                   ; |
#005B3091  |.  E8 BA292100            CALL 007C5A50                                                                                          ; \noita.007C5A50

hex_vals_from_disassembly = [
    [0x5634505c,0xacf68674,0x2c9ac076,0x981e2346,0x2e474a1f,0x29848a73,0xc220213a,0x75a31019,0x01fecf4e,0x2c7aa564,0x2bf7569a,0xf9b307f9,0x3e145ee9,0xeb76f050,0xb54a6af2,0x993474bb,0x5eea05e8,0x43ea988d,0xadde7d91,0x4136e1da,0x0101ef86,0x472533a7,0x3fe75e9e,0x90a4b336,0xc9b9c908,0x863f83a7,0x52329ab4,0x20c91280]
]
#    [0xb1c95194,0xeaf95a7c,0x2ca1eeba,0x981e2346,0x2e474a1f,0x29848a73,0xac567db9,0x75a31019,0x56f0b2ae,0x2c7a8998,0x9dfd44ec,0xf9b30744,0x7b7555aa,0x48353272,0xcc6a521c,0x993f346f,0xe9153d2e,0x53c3db0d,0x7293312c,0x628375f9,0xe49c1fef,0xb40dac02,0xccc378b2,0x537dbb53,0x4d4eaf5f,0xf319978d,0x40e1fc47,0xbca3f152,0xbf905626,0x00000000],
#    [0x1cf72f99,0x8634c1ef,0x2ca1f81b,0x981e2346,0x2e474a1f,0x29848a73,0xe1637be9,0x75a31019,0xb914ade3,0xe2cfe1d3,0xb723d349,0x786f45ab,0x48c7c97b,0xbee5b2a5,0xef63311a,0x2cbc058b,0x655c358a,0xae1bc859,0x797cd4b3,0x805b0e68,0x64bf17b9,0x87eb66f8,0xc737f7dd,0x40a4cabc,0x4f299b43,0x8dfe0c08,0xe0b4b2f4,0x2aabf66d,0xfae456c4,0x5a0d593c,0x072a8e6a,0x2b885f6a,0x616cf703,0x00002d28],
#    [0xba591cfd,0xe339e9b5,0x9f5fdb97,0x40aa767c,0x6a205b2d,0x292a2b08,0xe906ad86,0x2819fcb0,0x2d7097c7,0xb3ad535d,0x5f701c14,0xe25103af,0x3d510e03,0x7941b070,0x0e4ab73f,0x7d50d317,0x71e3af41,0x2a497ecf,0xc25d5cb0,0x87dfd311,0x00ae0a79,0xed860703,0x07cb6914,0x31468f6d,0x856d0002,0xfac360d1,0x9449c363,0x47499296,0x4b209af6,0x00000000],
#    [0x3f7f2d6f,0xbc7824f9,0xd99610d2,0xec6ae62e,0x9c10ea2f,0x2929e6c7,0xaf3a9d6b,0x3f77f101,0x72274d9d,0x867e7502,0x89efd32a,0x888f5ab2,0x80a77a7b,0xae3ea520,0x1bcfa31f,0x7d640202,0xc2abe496,0x40c36cc3,0x8a590904,0x2584e684,0xeb45f210,0xe9d5b567,0x1f571e0d,0x40d17965,0x7628b91f,0xec75a14d,0x70e3ed4a,0x7ee7240c,0xd76e5ea0,0xb536c25e,0xd4da8afe,0x2a9c303c,0xec314373,0xedaf6daf,0x96eca434,0x61f5113b,0x9fb1a087,0x281000c2,0x08a797d1,0x00000000],
#    [0x9445728a,0x7e7550ff,0x0d0f6513,0xf30328d5,0x9d27ce70,0x292a0d5c,0x52a05d69,0xbfca758c,0xe8109a74,0x251a1f3f,0x5dedc516,0x24d30587,0x44e5f584,0xb3d39014,0x5790c997,0x82380e0a,0xb411f01b,0xe2449c62,0x7ebe9feb,0xb5e7969a,0x4471d7ec,0x4a9c0282,0x866a064b,0x313a62bf,0xa8f7fe37,0x29b312b3,0xeccf2773,0x79186c2a,0x3f22c3ac,0xb85b08f3,0xf689a796,0x286b232d,0x0577b0f1,0x4eeb3967,0x42200715,0x0000020c],
#    [0xd85141c4,0x76b4f66f,0x910a0cde,0x8f93f5f0,0x84925ae2,0x2929e6c7,0x29a68a25,0x40933e6d,0xc75f5618,0xc57372ac,0x794787b0,0xbb64926d,0xb2dbe0fe,0xf1fe39ca,0x936186e5,0x474efd70,0x6cad7fcf,0xc342342e,0x81bafa5d,0xe7a638fd,0x40004d4a,0x29a2c904,0x5cdb6750,0xb62839cb,0xfd8931dd,0x8dfa2566,0x030d69c9,0xee71ed89,0x22f7029a,0xce69520b,0x4f349ac3,0x4748bf1d,0x9690947d,0x00013c03],
#    [0x789603e6,0xe339e97e,0xb2c91190,0x8f93f5e9,0x84925ae2,0x2929e6c7,0x4feb4015,0x409374a5,0xf7e604ea,0x94979e7e,0x01bcc357,0x4a96793f,0x36f40675,0xc355c0a8,0xb0f85513,0x2a752013,0x1b30e279,0xbc7decdd,0x8a93175e,0xc62c6bc0,0x63dafb6f,0x9781e76a,0xf3ba1e66,0xb0a58e3b,0x641fde95,0x297c940b,0x7874c807,0x95120e03,0x1017d733,0xf6a5f2ff,0xdf851acf,0x9540156f,0x2fdb567c,0x2167abfb],
#    [0xe3c3e1eb,0x7e7550f0,0x67eb65a7,0x8f93f5f3,0x84925ae2,0x2929e6c7,0x5d0b8d5d,0x40935218,0xa3e4e814,0xc671e036,0xdc181d46,0x5047870a,0x3dbac96b,0x85653473,0xaa9846f1,0x24ee71d2,0xc9269dc8,0x76ba6749,0xa9c340c6,0x8da82039,0x32d0143b,0x802c4c1b,0xb02e0347,0x77df0666,0x5cb83226,0x8fbb8712,0x99246bfc,0x569c4f81,0xa564670b,0xb4e02af6,0xeb81e037,0x5159ba32,0x0000008c,0x00000000]
#]

hex_vals = hex_vals_from_disassembly

def to_base_7(n):
    if n < 7: return str(n)
    else: return to_base_7(n // 7) + str(n % 7)

for i in range(len(hex_vals)):
    b7_concat = ''

    print("\n==============================================================================================================")
    print("==============================================================================================================\n")

    for j in range(0, len(hex_vals[i]), 2):
        h0 = hex_vals[i][j]
        h1 = hex_vals[i][j+1]
        print(f"Two hex values taken from the disassembly: 0x{h0:02x} 0x{h1:02x}")
        h_shift = h1 << 32 | h0
        print(f"Put them together: {hex(h_shift)} = 0x{h1:02x} << 32 | 0x{h0:02x}")
        print(f"Hex value {hex(h_shift)} is {h_shift} in base10")
        b7_h_shift = to_base_7(h_shift)
        print(f"The hex {hex(h_shift)} ({h_shift}) value in base7 is: {b7_h_shift}")
        print(f"Concat that base7 value of {b7_h_shift} onto the base7 string to print at the end.\n")
        b7_concat += b7_h_shift
        #print(f"current full base7 string is: {b7_concat}\n")

    print(f"The full base7 string built from those values is: {b7_concat}")

    print(f"\nThen the 0's, even though they are significant, are just stripped...\n")
    # b7_concat has the complete base7 string, including zeros
    b7_concat_no_zero = ''.join( c for c in b7_concat if c not in '0')
    # b7_concat_no_zero has the base7 string without zeros
    print(f"Full base7 string with the 0's removed: {b7_concat_no_zero}")
    b7_concat_no_zero_nl_after_6 = b7_concat_no_zero.replace("6", "6\n")

    print(f"\nBase7 string with newlines inserted after the '6's:\n{b7_concat_no_zero_nl_after_6}")

    print(f"Now take that \"string\" and subtract 1 from each digit, which you can since theres no zeros\n")

    b6_str = ''
    for k in range(len(b7_concat_no_zero_nl_after_6)):
        d = b7_concat_no_zero_nl_after_6[k]
        if isinstance(d, str) and d.isnumeric():
            b6_str += str(int(d)-1)

    # b6_str has the complete base6 string
    print(f"Newly created base6 string created from subtracting 1 from each base7 digit: {b6_str}\n")

    b6_str_nl_after_5 = b6_str.replace("5", "5\n")
    print(f"Base6 string with newlines inserted after the 5's:\n{b6_str_nl_after_5}")

    b6_arr = []
    b6_chr_i = 0
    for l in range(len(b6_str)):
        b6_chr = b6_str[l]
        if isinstance(b6_chr, str) and b6_chr.isnumeric() and int(b6_chr) == 5:
            b6_arr.append(b6_str[b6_chr_i:l]+"5")
            b6_chr_i = l+1
    #print(f"{b6_arr}") 

    top_line = ''
    bottom_line = ''
    for l in range(0, len(b6_arr), 2):
        top_line += b6_arr[l]
        bottom_line += b6_arr[l+1]

    print(f"If read as in english:\n{top_line}\n{bottom_line}\n")

    top_line_no_5s = ''.join( c for c in top_line if c not in '5')
    bottom_line_no_5s = ''.join( c for c in bottom_line if c not in '5')

    print(f"And the same with the 5s stripped:\n{top_line_no_5s}\n{bottom_line_no_5s}\n")

    print(f"Convert that base6 line to base5 ... by treating the 5's as newlines and stripping them.")

    b5_from_b6_by_strpping_5s = b6_str.split('5')
    for l in range(len(b5_from_b6_by_strpping_5s)):
        print(f"{b5_from_b6_by_strpping_5s[l]}")

    arr = []
    n = 0
    for l in range(len(top_line_no_5s)):
        if (l % 2 == 0):
            arr.append(top_line_no_5s[l+n])
            arr.append(top_line_no_5s[l+1+n])
            arr.append(bottom_line_no_5s[l+n])
        else:
            arr.append(bottom_line_no_5s[l+1+n])
            arr.append(bottom_line_no_5s[l+n])
            arr.append(top_line_no_5s[l+1+n])
            n = n + 1
        if ((l+n+1) == len(bottom_line_no_5s)): break

    print(f"Finally in \"trigram\" reading order:\n")
    trigram_str = ''
    for l in range(0, len(arr), 3):
        trigram_str += arr[l]+arr[l+1]+arr[l+2]

    print(f"{trigram_str}\n")

    print(f"{[trigram_str[i:i+3] for i in range(0, len(trigram_str), 3)]}\n")

    print(f"{[int(trigram_str[i:i+3], 5) for i in range(0, len(trigram_str), 3)]}\n")
    print("\n\n==============================================================================================================")
    print("==============================================================================================================\n")

    print("\n\n")
