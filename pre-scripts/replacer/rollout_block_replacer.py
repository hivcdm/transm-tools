import os
from lxml import etree

# === Configuration ===
input_root = "MIA_1300_copy_transmission_replaced"
output_root = "MIA_1300_copy_transmission_rollout_replaced"
os.makedirs(output_root, exist_ok=True)



new_tc_str="""
      <rolloutTreatmentFiles>
        <rolloutFile>
          <time>0</time>
          <fileName>07212021B_NoART.in</fileName>
          <fileNumber>0</fileNumber>
          <popToApply>0</popToApply>
          </rolloutFile>
                          <!-- Rollout starts in 2007, EXP4 Mortality an increase of 200 from 2007-2012, then a linear interpolation from 2012 to 2021, where 2021 has 50% of the current values, NMR 06 07 2023-->
                          <!-- Feb 1st 2007 (time 600 is January), NMR, 200 increase of the origianl AIDS death probabilities-->
                          <rolloutFile>
            <time>601</time> <!-- OTHERS O-->
            <fileName>62M_14_H44m_EXP4.in</fileName>
            <fileNumber>1</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>601</time>
            <fileName>62M_14_B44m_EXP4.in</fileName>
            <fileNumber>2</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>601</time>
            <fileName>62M_14_H44m_EXP4.in</fileName>
            <fileNumber>3</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>601</time>
            <fileName>62M_14_W44n_EXP4.in</fileName>
            <fileNumber>4</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
  
  <!-- New In file, for 2013, with same ART strategy than the previous file (2007), but with a 20% reduction of the currend AIDS mortality probabilities, NMR 05 23 2023.-->                  
  <!-- Jan 1st 2013, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile>
            <time>672</time> <!-- OTHERS O-->
            <fileName>62Mb_14_H44m_EXP4.in</fileName>
            <fileNumber>5</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>672</time>
            <fileName>62Mb_14_B44m_EXP4.in</fileName>
            <fileNumber>6</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>672</time>
            <fileName>62Mb_14_H44m_EXP4.in</fileName>
            <fileNumber>7</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>672</time>
            <fileName>62Mb_14_W44n_EXP4.in</fileName>
            <fileNumber>8</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- we create a new set of  IN files using linear aproximations for LTC, LTF and RTC between 2013 and 2019, 2020 and 2021 were added later, NMR-->
                          <!-- Jan 1st 2014, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>684</time>
            <fileName>63M_14_H44m_EXP4.in</fileName>
            <fileNumber>9</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B1-->
            <time>684</time>
            <fileName>63M_14_B44m_EXP4.in</fileName>
            <fileNumber>10</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H1-->
            <time>684</time>
            <fileName>63M_14_H44m_EXP4.in</fileName>
            <fileNumber>11</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W1-->
            <time>684</time>
            <fileName>63M_14_W44n_EXP4.in</fileName>
            <fileNumber>12</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
            
              <!-- Jan 1st 2015, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>696</time>
            <fileName>64M_14_H44m_EXP4.in</fileName>
            <fileNumber>13</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>696</time>
            <fileName>64M_14_B44m_EXP4.in</fileName>
            <fileNumber>14</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>696</time>
            <fileName>64M_14_H44m_EXP4.in</fileName>
            <fileNumber>15</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>696</time>
            <fileName>64M_14_W44n_EXP4.in</fileName>
            <fileNumber>16</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2016, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile>
            <time>708</time> <!-- OTHERS O-->
            <fileName>65M_14_H44m_EXP4.in</fileName>
            <fileNumber>17</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>708</time>
            <fileName>65M_14_B44m_EXP4.in</fileName>
            <fileNumber>18</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>708</time>
            <fileName>65M_14_H44m_EXP4.in</fileName>
            <fileNumber>19</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>708</time>
            <fileName>65M_14_W44n_EXP4.in</fileName>
            <fileNumber>20</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2017, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>720</time>
            <fileName>66M_14_H44m_EXP4.in</fileName>
            <fileNumber>21</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>720</time>
            <fileName>66M_14_B44m_EXP4.in</fileName>
            <fileNumber>22</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>720</time>
            <fileName>66M_14_H44m_EXP4.in</fileName>
            <fileNumber>23</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>720</time>
            <fileName>66M_14_W44n_EXP4.in</fileName>
            <fileNumber>24</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2018, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>732</time>
            <fileName>67M_14_H44m_EXP4.in</fileName>
            <fileNumber>25</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>732</time>
            <fileName>67M_14_B44m_EXP4.in</fileName>
            <fileNumber>26</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>732</time>
            <fileName>67M_14_H44m_EXP4.in</fileName>
            <fileNumber>27</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>732</time>
            <fileName>67M_14_W44n_EXP4.in</fileName>
            <fileNumber>28</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2019, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>744</time>
            <fileName>68M_14_H44m_EXP4.in</fileName>
            <fileNumber>29</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>744</time>
            <fileName>68M_14_B44m_EXP4.in</fileName>
            <fileNumber>30</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>744</time>
            <fileName>68M_14_H44m_EXP4.in</fileName>
            <fileNumber>31</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>744</time>
            <fileName>68M_14_W44n_EXP4.in</fileName>
            <fileNumber>32</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- THE NEW FILES START HERE, NMR-->
                          <!-- BASELINE WITH 2020 AND 2021 VALUES FOR ltc AND SAME TREND FOR rtc AND ltf, NMR-->
                          <!-- Jan 1st 2020, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>756</time>
            <fileName>69M_14_H44m_EXP4.in</fileName>
            <fileNumber>33</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>756</time>
            <fileName>69M_14_B44m_EXP4.in</fileName>
            <fileNumber>34</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>756</time>
            <fileName>69M_14_H44m_EXP4.in</fileName>
            <fileNumber>35</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>756</time>
            <fileName>69M_14_W44n_EXP4.in</fileName>
            <fileNumber>36</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2021, NMR, 7 decrease AIDS death prob.-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>768</time>
            <fileName>70M_14_H44m_EXP4.in</fileName>
            <fileNumber>37</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>768</time>
            <fileName>70M_14_B44m_EXP4.in</fileName>
            <fileNumber>38</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>768</time>
            <fileName>70M_14_H44m_EXP4.in</fileName>
            <fileNumber>39</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>768</time>
            <fileName>70M_14_W44n_EXP4.in</fileName>
            <fileNumber>40</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- OPTIMLAL LTC MODEL, SAME TREND FOR rtc AND ltf, ASYMPTOTIC GROWHT FOR ltc WITH F(x) = 1/x, OPTIMAL VALUE = 95%, since 2022 to 2033 NMR-->
                          <!-- Jan 1st 2022, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>780</time>
            <fileName>71M_14_H44m_EXP4.in</fileName>
            <fileNumber>41</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>780</time>
            <fileName>71M_14_B44m_EXP4.in</fileName>
            <fileNumber>42</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>780</time>
            <fileName>71M_14_H44m_EXP4.in</fileName>
            <fileNumber>43</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>780</time>
            <fileName>71M_14_W44n_EXP4.in</fileName>
            <fileNumber>44</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
  
                          <!-- Jan 1st 2023, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>792</time>
            <fileName>72M_14_H44m_EXP4.in</fileName>
            <fileNumber>45</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>792</time>
            <fileName>72M_14_B44m_EXP4.in</fileName>
            <fileNumber>46</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>792</time>
            <fileName>72M_14_H44m_EXP4.in</fileName>
            <fileNumber>47</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>792</time>
            <fileName>72M_14_W44n_EXP4.in</fileName>
            <fileNumber>48</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2024, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>804</time>
            <fileName>73M_14_H44m_EXP4.in</fileName>
            <fileNumber>49</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>804</time>
            <fileName>73M_14_B44m_EXP4.in</fileName>
            <fileNumber>50</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>804</time>
            <fileName>73M_14_H44m_EXP4.in</fileName>
            <fileNumber>51</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>804</time>
            <fileName>73M_14_W44n_EXP4.in</fileName>
            <fileNumber>52</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2025, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>816</time>
            <fileName>74M_14_H44m_EXP4.in</fileName>
            <fileNumber>53</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>816</time>
            <fileName>74M_14_B44m_EXP4.in</fileName>
            <fileNumber>54</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>816</time>
            <fileName>74M_14_H44m_EXP4.in</fileName>
            <fileNumber>55</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>816</time>
            <fileName>74M_14_W44n_EXP4.in</fileName>
            <fileNumber>56</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2026, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>828</time>
            <fileName>75M_14_H44m_EXP4.in</fileName>
            <fileNumber>57</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>828</time>
            <fileName>75M_14_B44m_EXP4.in</fileName>
            <fileNumber>58</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>828</time>
            <fileName>75M_14_H44m_EXP4.in</fileName>
            <fileNumber>59</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>828</time>
            <fileName>75M_14_W44n_EXP4.in</fileName>
            <fileNumber>60</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2027, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>840</time>
            <fileName>76M_14_H44m_EXP4.in</fileName>
            <fileNumber>61</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>840</time>
            <fileName>76M_14_B44m_EXP4.in</fileName>
            <fileNumber>62</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>840</time>
            <fileName>76M_14_H44m_EXP4.in</fileName>
            <fileNumber>63</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>840</time>
            <fileName>76M_14_W44n_EXP4.in</fileName>
            <fileNumber>64</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2028, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>852</time>
            <fileName>77M_14_H44m_EXP4.in</fileName>
            <fileNumber>65</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>852</time>
            <fileName>77M_14_B44m_EXP4.in</fileName>
            <fileNumber>66</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>852</time>
            <fileName>77M_14_H44m_EXP4.in</fileName>
            <fileNumber>67</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>852</time>
            <fileName>77M_14_W44n_EXP4.in</fileName>
            <fileNumber>68</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2029, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>864</time>
            <fileName>78M_14_H44m_EXP4.in</fileName>
            <fileNumber>69</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>864</time>
            <fileName>78M_14_B44m_EXP4.in</fileName>
            <fileNumber>70</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>864</time>
            <fileName>78M_14_H44m_EXP4.in</fileName>
            <fileNumber>71</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>864</time>
            <fileName>78M_14_W44n_EXP4.in</fileName>
            <fileNumber>72</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2030, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>876</time>
            <fileName>79M_14_H44m_EXP4.in</fileName>
            <fileNumber>73</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>876</time>
            <fileName>79M_14_B44m_EXP4.in</fileName>
            <fileNumber>74</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>876</time>
            <fileName>79M_14_H44m_EXP4.in</fileName>
            <fileNumber>75</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>876</time>
            <fileName>79M_14_W44n_EXP4.in</fileName>
            <fileNumber>76</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2031, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>888</time>
            <fileName>80M_14_H44m_EXP4.in</fileName>
            <fileNumber>77</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>888</time>
            <fileName>80M_14_B44m_EXP4.in</fileName>
            <fileNumber>78</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>888</time>
            <fileName>80M_14_H44m_EXP4.in</fileName>
            <fileNumber>79</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>888</time>
            <fileName>80M_14_W44n_EXP4.in</fileName>
            <fileNumber>80</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2032, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>900</time>
            <fileName>81M_14_H44m_EXP4.in</fileName>
            <fileNumber>81</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>900</time>
            <fileName>81M_14_B44m_EXP4.in</fileName>
            <fileNumber>82</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>900</time>
            <fileName>81M_14_H44m_EXP4.in</fileName>
            <fileNumber>83</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>900</time>
            <fileName>81M_14_W44n_EXP4.in</fileName>
            <fileNumber>84</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>
                        
                          <!-- Jan 1st 2033, NMR-->
                          <rolloutFile> <!-- OTHERS O-->
            <time>912</time>
            <fileName>82M_14_H44m_EXP4.in</fileName>
            <fileNumber>85</fileNumber>
            <popToApply>7</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- BLACKS B-->
            <time>912</time>
            <fileName>82M_14_B44m_EXP4.in</fileName>
            <fileNumber>86</fileNumber>
            <popToApply>5</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- HISPANICS H-->
            <time>912</time>
            <fileName>82M_14_H44m_EXP4.in</fileName>
            <fileNumber>87</fileNumber>
            <popToApply>6</popToApply>
          </rolloutFile>
                          <rolloutFile> <!-- WHITES W-->
            <time>912</time>
            <fileName>82M_14_W44n_EXP4.in</fileName>
            <fileNumber>88</fileNumber>
            <popToApply>4</popToApply>
          </rolloutFile>

      </rolloutTreatmentFiles>
"""  # Replace this XML snippet with your full updated content
new_rollout_element = etree.fromstring(new_tc_str)

# === Walk through all XMLs under MIA_1300/MIAMI_*/batch/*.xml
for root_dir, _, files in os.walk(input_root):
    for file in files:
        if not file.endswith(".xml"):
            continue

        input_path = os.path.join(root_dir, file)
        rel_path = os.path.relpath(input_path, input_root)
        output_path = os.path.join(output_root, rel_path)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        print(f"\n🔧 Processing {input_path}...")

        try:
            parser = etree.XMLParser(remove_blank_text=True)
            tree = etree.parse(input_path, parser)
            root = tree.getroot()

            # Find <rolloutTreatmentFiles>
            old_blocks = root.xpath(".//rolloutTreatmentFiles")
            if not old_blocks:
                print("  ❌ No <rolloutTreatmentFiles> block found.")
                continue

            for old_block in old_blocks:
                parent = old_block.getparent()
                idx = parent.index(old_block)

                if idx > 0 and isinstance(parent[idx - 1], etree._Comment):
                    parent.remove(parent[idx - 1])
                    idx -= 1

                parent.remove(old_block)
                parent.insert(idx, etree.fromstring(etree.tostring(new_rollout_element)))
                print("  ✅ Replaced <rolloutTreatmentFiles>.")

            tree.write(output_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
            print(f"  💾 Saved to: {output_path}")

        except Exception as e:
            print(f"  ❌ Error processing {input_path}: {e}")

print("\n✅ All files processed.")

