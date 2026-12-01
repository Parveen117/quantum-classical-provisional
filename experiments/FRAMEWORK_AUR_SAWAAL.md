# Framework ko kaise samjhayen

## Meeting mein 30 second ka jawaab

“Hum ek quantum calculator aur usko jaanchne ka tareeqa bana rahe hain. Lab apne circuit mein ek chhoti galti chhupa sakti hai. Hum pehle likhenge ki kaunsi reading us galti ko dikha sakti hai aur kis detector par kitne pratishat clicks ki ummeed hai. Lab khud photons ginegi. Agar hum correction batate hain, lab use ek nayi setting par jaanchegi. Pehli maang ek optical bench, ek reference raasta aur saath kaam karne wala experimental scientist hai.”

## Ek misaal jo khud samjha sakte ho

Ek photon do mumkin raaston se guzar sakta hai. *Phase* ka matlab hai ki ek raaste ki lehar doosre ke muqable apne chakkar mein kitni aage hai. Maan lo do devices photon ko bilkul sahi output tak pahuncha rahe hain. Device B mein us raaste ki lehar chauthai chakkar aage hai. Sirf “photon kahan pahuncha?” poochhne par dono ek jaise dikhte hain. Isi maayne mein pehli measurement **andhi** hai.

Ab ek jaana-pehchana raasta reference ke taur par rakho aur dono lehron ko phir milao. Jab dono amplitudes barabar hon, chune hue detector ki ideal probability is equation se milti hai.

$$p_+(\phi)=\frac{1+\cos\phi}{2}.$$

| Relative phase | Hisaab | 100 saaf detections mein ideal ummeed |
| --- | --- | --- |
| Sahi device, 0° | (1 + 1)/2 = 1 | Chune hue detector par 100 |
| Quarter-cycle galti, 90° | (1 + 0)/2 = 1/2 | Usi detector par ausatan 50 |

50 ek average hai. Kisi din 47 aa sakte hain. Agar example mein 100 mein 47 aaye, observed proportion 0.47 hai aur 0.50 ke muqable residue −0.03 hai. Sirf is farq se galti ka faisla nahin hota. Kitne trials hue, kitne photons kho gaye, calibration kitni sahi thi, aur pehle kaun-si had maani thi, sab dekhna padega. Ek reference reading +90° aur −90° ko bhi ek jaisa dikhaati hai. Sign jaanne ke liye doosra analyzer angle chahiye. [Pura blind test](01_blind_phase.md)

## Repo ke shabdon ka bench par matlab

| Shabd | Agar panel poochhe toh kya kahen |
| --- | --- |
| State | Run mein kya taiyar kiya tha. Misal ke liye ek photon do optical raaston par. |
| Operator | State par ki gayi kriya. Ek phase shifter ek raaste ki lehar ko aage ya peeche karta hai. |
| Observer | Kaun-sa sawaal, kaun-si reference aur kaun-si reading chuni gayi. Is experiment mein insaan ke hosh ya chetna ka koi parameter nahin hai. |
| Kernel | Device mein aise badlav jinse chuni reading bilkul nahin badalti, ya local model mein pehle order par nahin badalti. Agar wahi badlav hamare target ko badal de, un readings se jawaab tay nahin ho sakta. |
| Seam | Jahan do descriptions milti hain, jaise calculator ki prediction aur detector ki ginti. Yahin hum dono ko ek hi wavelength, setting, unit aur denominator par laate hain. |
| Ledger | Run ka hisaab. Kisne kya taiyar kiya, kitne attempts hue, kya count hua, kya miss hua, aur temperature ya calibration kaise badle. |
| Residue aur closure | Bacha hua farq aur us par faisla. Is test mein closure tab milegi jab pehle se chune comparison aur controls apni tay uncertainty mein aayen. |

Agar panel maths maange, chhote badlav ko vector $x$, readings ko $Sx$ aur jis cheez ka jawaab chahiye use $\Pi x$ likho. Local linear model ki kasauti hai $\ker S\subseteq\ker\Pi$. Matlab, jo farq sensor chhupa deta hai, woh target ko bhi waise hi chhodna chahiye. Varna do sahi-sahi sambhav devices same reading denge aur unka jawaab alag hoga. Ek aur independent reading ki zarurat hai. Jab noise bada ho, sirf is mathematical test ka pass hona kaafi nahin hai. [Observer ki derivation](../phase_seam_foundation/PHOTONIC_OBSERVER.md)

**Calculator ke andar hota kya hai?** Hum input dete hain ki photon kaise taiyar hua, kaun-se raaste khule hain aur detector kis basis mein padha jaayega. Calculator har raaste ka amplitude, yaani size aur phase wali quantity, aage le jaata hai. Ek hi outcome tak pahunchne wale indistinguishable raaston ke amplitudes judte hain. Unke sum ke magnitude ka square probability deta hai. Lab ek baar mein ek click dekhti hai. Bahut se attempts milkar probability ka estimate dete hain. Framework saath mein preparation, measurement ka tareeqa, calibration aur run ki history rakhta hai, taaki doosri team wahi sawaal dobara poochh sake. Jab data kam hon ya target andha ho, sahi output “abhi pata nahin” bhi ho sakta hai. [Repo mein run ki paanch coordinates](../README.md#1-quantum-classical-recognition-state)

## Panel ke aam sawaal

| Sawaal | Seedha jawaab |
| --- | --- |
| Ismein apna kaam kya hai? | Interference, Bell pairs aur GHZ pehle se established physics hain. Hamara calculator exact predictions aur unki assumptions likhta hai. Apna engineering test hai ki equal photon budget par sahi measurement chun kar ek blind fault ko lab ki standard calibration se kitna behtar sudhaar paate hain. Iska faisla host ke naye data se hoga. |
| Jab measurement andhi hai toh calculator raaz kaise jaanta hai? | Us stage par woh dono possibilities khuli rakhta hai. Pehle se bata sakta hai ki kaunsi extra measurement unhe alag karegi. Lab asli label baad mein kholti hai. |
| Ek photon aur teen photons wale test mein kya farq hai? | Pehle mein optical operation ki phase jaanchte hain. Teen-photon test mein har photon se ek bit milti hai. Chune hue bases mein ek ya do bits ki ginti se herald detector ka label chhupa rehta hai. Teen bits mein 1 ki ginti even ya odd ho sakti hai. [Asli bit patterns](03_three_photon_fusion.md) |
| Kya even/odd dikhte hi entanglement saabit ho gaya? | Classical bits bhi aisa pattern de sakti hain. Alag analyzer settings mein state ki quality, yaani fidelity, naapenge. Teenon ka entanglement tab report karenge jab trusted measurements mein uski lower confidence bound 1/2 se upar ho. |
| 0.90 ka number kahan se aata hai? | 0.90 source ka design target aur ek misaal hai. Real visibility pehle do photons se naapenge. Us number aur uski uncertainty se alag fusion experiment ka prediction lock karenge. [Do runs ka comparison](03_three_photon_fusion.md#does-the-first-experiment-predict-the-next-one) |
| Ek experiment mein do photons se agli reading predict hoti hai. Doosre mein har jodi same hote hue bhi teenon ka result kaise badla? | Pehle wale fusion model mein bas do tarah ke events ka mixture maana hai. Usi shart par ek measured number kaafi hai. Teen-input splitter mein ek aur phase hai jo teenon states ke beech poora chakkar banata hai. Har jodi ka overlap us phase ki jaankari nahin deta. Isi wajah se same 25% pair visibility ke saath ideal triple rate 19.44% ya 8.33% ho sakta hai. [Teen-input experiment](04_collective_phase.md) |
| Agar phase ko laser se dekh sakte hain toh single photons kyun? | Laser pehla interferometer aur controller saste probe se jaanch sakta hai. Ek herald ek photon aane ki soochna deta hai. Kitni baar ek saath extra photons aa jaate hain, woh alag naapte hain. Teen-photon claim ke liye waqai joint photon detections aur unki statistics chahiye. [Source ko kaise jaanchen](02_source_and_interference.md) |
| 2,056 qubits, IBM aur apna chip kitni door hain? | 2,056-qubit figure PC par ek khaas circuit ki chuni hui correlations ka hai. IBM par alag error-detection test hua hai. Apna 810 nm chip abhi design aur fabrication ke beech hai. [Teenon ke records](README.md#what-is-already-on-record) |
| Room temperature ka saboot kya hoga? | Chip, source crystal, detector sensor aur kamre ka temperature log karenge. Cooling on thi ya off, yeh bhi likhenge. Kamra 25 °C aur detector 18 °C ho toh 15 °C wali shart pass ho sakti hai, phir bhi detector kamre se thanda hai. [Thermal test](05_chip_and_temperature.md) |
| Agar result hamare hisaab se alag aaye? | Pehle controls, losses aur uncertainty dekhenge. Agar ye saaf hain aur farq tay had ke bahar hai, us setting par model fail report karenge. Data dekhkar badli explanation ko agle naye run mein jaanchenge. |
| Funding, lab aur kitna waqt chahiye? | Pehli zarurat existing optical bench aur independent operator hai. Multi-photon run ka waqt pilot ke measured coincidence rate se niklega. Agar usable events ki rate ek per minute ho, 200 events ke liye lagbhag 200 minutes exposure chahiye, setup aur calibration uske alag. Yeh misaal hai, lab ka measured rate ya quote nahin. |
| Kya isse world-first chip, quantum advantage ya poora framework prove ho jayega? | Successful run ka nateeja us device, us operation aur un conditions tak hai. Engineering advantage ke liye fair baseline chahiye. Nai physics ke liye standard model se alag numerical prediction aur independent replication chahiye. |

Agar kisi number ka jawaab abhi maloom nahin hai, tum keh sakte ho **“Yeh abhi model ka input hai. Isko kaunsi measurement tay karegi, woh hamne protocol mein likhi hai.”** [Sabhi experiments](README.md)
