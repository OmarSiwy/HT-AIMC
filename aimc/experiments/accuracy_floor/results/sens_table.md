Per view: accuracy = parameters whose +-20 % moves the pooled SNR by >= 0.3 dB outside noise (the two steps shown, dB; 1 dB of SNR is about -0.007 nat of D near the threshold, from relate.py). t_iss = parameters moving the MVM time by >= 1 % (minus/plus). "no accuracy cost" = timing parameters whose +-20 % moved t_iss but not the SNR by more than 0.05 dB: the model does not couple them, so nothing in this floor stops a search from shrinking them.

| view | metric | base SNR (sd over 6 seeds) | accuracy-binding (dB at -20 % / +20 %, integers -1/+1) | t_iss-binding (-20 % / +20 %) | timing parameters with no accuracy cost | energy (top 2) |
|---|---|---|---|---|---|---|
| a01_xbar_tia | floor | 31.1 (0.11) | sigma_g +0.4/-0.5, sigma_adc +0.4/-0.4, sigma_nu +0.3/-0.3 | t_bit -11/+11 %, tau_bl -7/+7 %, n_tau -7/+7 % | t_dac, tau_bl, nbit, t_bit | nbit -15/+29 %, p_tia -2/+2 % |
| a02_xbar_isaac | floor | 27.3 (0.08) | sigma_adc +1.2/-1.1, sigma_os +0.5/-0.4 | t_conv -18/+18 %, tau_bl -2/+2 %, n_tau -2/+2 % | tau_bl, t_conv | nbit -16/+33 % |
| a03_xbar_cco | floor | 31.0 (0.08) | sigma_cco +0.5/-0.6, sigma_g +0.4/-0.5, sigma_nu +0.3/-0.3 | nbit -50/+99 %, t_cco -20/+20 % | nbit, t_cco | nbit -50/+100 %, t_cco -20/+20 % |
| a04_flash_subvt | floor | 25.0 (0.03) | n_sub -1.1/+0.8, sigma_vt +0.9/-0.9, sigma_adc +0.6/-0.6 | tau_bl -17/+17 %, n_tau -17/+17 %, t_bit -3/+3 % | tau_bl, n_tau, nbit, t_bit | nbit -17/+34 % |
| a05_cap_sram | floor | 28.3 (0.05) | sigma_adc +1.6/-1.3, sigma_os +0.6/-0.6 | t_bit -16/+16 %, nbit -10/+10 %, t_cmp -2/+2 % | t_cmp, t_sh, nbit, t_bit | nbit -17/+34 % |
| a06_vmode_rram | floor | 27.0 (0.09) | g_c +2.7/-1.7, g_d -2.0/+2.1, v_rd -1.3/+1.2 | g_c +12/-8 %, c_bl -10/+10 %, n_tau -10/+10 % | c_bl, n_tau, nbit, t_bit | e_neu -19/+19 % |
| a07_mram_rsum | floor | 34.0 (0.24) | tmr -2.5/+0.3, sigma_r +0.4/-2.3 | r_l -17/+17 %, c_s -17/+17 %, tmr -10/+10 % | t_pre, t_tdc | e_tdc -12/+12 %, c_s -5/+5 % |
| a08_pwm_time | floor | 30.9 (0.09) | sigma_tdc +0.5/-0.5, sigma_g +0.4/-0.5, sigma_nu +0.3/-0.3 | nbit -31/+62 %, t_tdc -12/+12 %, t_pwm -7/+7 % | t_pwm, nbit, t_tdc | e_tdc -11/+11 %, t_pwm -8/+8 % |
| a09_gain_cell | floor | 26.9 (0.08) | sigma_adc +1.1/-1.0, sigma_vt +0.4/-0.5, sigma_os +0.5/-0.4 | t_bit -10/+10 %, tau_bl -10/+10 %, n_tau -10/+10 % | tau_bl, nbit, t_bit | nbit -17/+34 % |
| a10_sa_ref | floor | 34.3 (0.00) | none | t_clk -20/+20 % | t_clk | e_mac -18/+18 %, e_io -2/+2 % |
| c01_tall_seg | floor | 29.9 (0.05) | nbit -10.7/+0.0, v_ref -1.7/+1.3, n_avg +1.6 | n_avg +100/+100 %, n_il +100/-33 %, t_bit -20/+20 % | n_il, t_bit | n_avg +99/+99 %, nbit -14/+28 % |
| c03_log_ramp | native | 32.7 (0.35) | v_ref -1.2/+1.2, ktc_on +0.8, c_u -0.6/+0.5 | n_il +100/-33 %, t_bit -20/+20 %, nbit -12/+13 % | nbit, n_il, t_bit | nbit -17/+33 % |
| c04_lora_border | floor | 29.9 (0.03) | nbit -10.7/+0.0, v_ref -1.7/+1.3, ktc_on +0.8 | n_il +100/-33 %, t_bit -20/+20 %, nbit -12/+12 % | n_il, t_bit | nbit -15/+30 %, e_dac -2/+2 % |
| d01_dig_tree | floor | 40.6 (0.00) | none | t_clk -20/+20 % | t_clk | e_mac -19/+19 % |
| n01_ascpa | floor | 33.4 (0.03) | sigma_adc +0.6/-0.7, c_u -0.3/+0.2 | n_il +100/-33 %, t_bit -20/+20 %, nbit -12/+12 % | nbit, t_bit, n_il | nbit -15/+29 %, e_hop -2/+2 % |
| n02_pingpong | floor | 31.0 (0.08) | sigma_g +0.4/-0.5, sigma_adc +0.3/-0.4, sigma_nu +0.3/-0.3 | t_conv -20/+20 % | t_conv | nbit -15/+30 %, e_conv_x -17/+17 % |
| n03_tdac | floor | 31.0 (0.04) | sigma_tdc +0.5/-0.6, sigma_tl +0.4/-0.5, tau_lsb -0.4/+0.2 | tau_lsb -20/+20 %, n_coh -20/+20 %, n_tdc +15/+0 % | n_tdc, n_coh | e_tdc -11/+11 %, e_st0 -7/+7 % |
| n04_hybrid_msb | floor | 35.0 (0.08) | nbit -1.3/+0.0, sigma_adc +0.4/-0.5 | t_bit -20/+20 %, nbit -14/+14 % | t_bit | nbit -12/+15 %, e_dmac -4/+4 % |
| n05_os_accum | floor | 31.1 (0.09) | sigma_g +0.4/-0.5, sigma_adc +0.4/-0.4, sigma_nu +0.3/-0.3 | tau_g -10/+10 %, n_tau -10/+10 %, t_bit -7/+7 % | t_dac, tau_g, nbit, t_bit | nbit -13/+25 %, p_int -5/+5 % |
| n06_abft | floor | 29.0 (0.07) | sigma_fast +0.8/-0.7 | t_bit -9/+9 %, nbit_c -7/+7 %, t_bit_fast -5/+5 % | tau_bl, n_tau, nbit_c, t_bit, t_bit_fast | nbit_c -13/+49 %, nbit -10/+20 % |
| n07_cap_bp_pipe | floor | 33.5 (0.01) | sigma_adc +0.6/-0.7 | t_bit -20/+20 %, nbit -12/+12 % | nbit, t_bit | nbit -17/+33 % |
| n08_casp | floor | 33.3 (0.07) | nbit -1.0/+0.0, sigma_adc +0.7/-0.7, alpha +0.4 | n_il +50/-25 %, t_bit -20/+20 %, nbit -14/+14 % | t_bit, n_il | nbit -11/+15 %, nbit_r -2/+6 % |
