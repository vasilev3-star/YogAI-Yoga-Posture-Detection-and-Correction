# YogAI Documentation: Hardware

## Design

When designing the physical side of YogAI, simplicity, flexibility, and affordability were of paramount concern. To study advanced swarm control algorithms requires an adaptable and robust physical foundation; to enable innovation in the software, the hardware had to be compact.

As such, hardware design choices were kept generic and open-source; the goal was to keep attention on what would improve the system, rather than having a simpler design. The result: an remote controlled, fast, and reliable swarm robotics control framework for the advancement of algorithmic research in attaching a camera for detecting yoga poses and giving live feedback.

### Robot

The updated robot includes the transmitter and controller receiver that allows manual movement ability for the robot.

### Camera

The camera has a transmitter that is connected to the camera and a 7.4V battery. Also with a RC832 Receiver that has a usb stick connected to the computer.

Also a 12V DC wire to connect to a outlet. Both are on the same frequency channels 35 for them to send and receive data.

## Architecture

### Robot

Included below is a updated bill of materials necessary for each robot's and yoga pose system's construction, followed by a wiring diagram and images of a finished system. Note that the photoresistor is optional, and could be replaced by any sensor relevant to the nature of an experiment for data feedback to the central server.

| Item                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Quantity | Price   |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ------- |
| [Amazon Basic 9V alkaline batteries (12 pack)](https://www.amazon.com/Amazon-Basics-Performance-All-Purpose-Batteries/dp/B0B4RSNDPG/ref=sr_1_1?crid=MD36INQUW6IQ&dib=eyJ2IjoiMSJ9.jdksCuZA3tRMgRWdj2flxa6Y8vmsBnBBqmwt0tCMljeMJSq8hA5H7LqgQ3qP1Nf-iI_GK9uUyToptt6kbC9UXcAdCnesKvGstcwkMlSawmxnHjWA1wpbDD9Lh6rV7ASVl-HQFuf4r9HYcBqvcCHf5q6ZCc31yhlDxj3vmEPmndsV8FvXheUTGOWK_okmhSdHec-JSwlN6RsHg9e3ItCW8tAenRKHMThxPivmXn_2ZFIyxLM1c8PSYKGxXTnIPBvZ4DFQ5ukmE5KRC3VQDReZKsgAFFXYia_P-goYljGv2PU.Ir5NlAh-EDW-EW1AgjcEuXZqUgDBDmFvgOzdjPk5FX4&dib_tag=se&keywords=amazon%2Bbasic%2B9v%2Balkaline%2Bbatteries%2B(12%2Bpack)&qid=1796838110&rdc=1&sprefix=%2Caps%2C75&sr=8-1&th=1) | 1        | \$11.23    |
| [9V battery connector, T-type (10 pcs)](https://www.amazon.com/Teqooza-9V-Battery-Connector-Cable-Connection/dp/B0BC8XZR9W/ref=sr_1_5?crid=HIFJZEDOFGVB&dib=eyJ2IjoiMSJ9.AVcOAyp2kvVr2bkR5EMg5J8IKoFw-gb5Nj3TDeq3K_bJmhoRCzmYsNDnRamp_-pVWmeXjSwC-BZqZoSepdt5TI_XGZTWgQtLUfZW4BWHoDThJsebyL2Ed8HaxpYhHK9sPLHwRgjstSzRCzvpRbaXjbQbLsnW1GFdE7AAfFJ71QTBC9TLQ1qHmTp_9kbrYNhQkM27GZH6neUyf_BaTHUL1uP4x1a1dCpbIQlKRTfeLo0.at5pYsSUMb4UYb4s2NYzHEFb5q77wuiX4WwnI20qNUE&dib_tag=se&keywords=9V+battery+connector%2C+T-type%2810+pcs%29&qid=1796835713&refinements=p_36%3A-700&rnid=386636011&sprefix=9v+battery+connector%2C+t-type+10+pcs+%2Caps%2C131&sr=8-5) | 1        | \$4.74     |
| [AKK KC04 5.8 GHz 600mW FPV camera/transmitter](https://www.amazon.com/AKK-Transmitter-700TVL-Degree-Quadcopter/dp/B01N5A6SHM/ref=sr_1_1?crid=1YNG3P7K5OUHB&dib=eyJ2IjoiMSJ9.4uLOfjECZajsY6eMvDbBtuPECYsaZKbLcUVM919FkfM91koS7GD--6Ee4ZWi14TiIm53Uphgn-FJJb0kIMrBBN9477_lZOyxfGeWV61tjNz8c-q64Q0SDvRHdQPxWAHaU9KXvGPsGa-ruaE1ereW6scSRtZIsaXrlyUyta1FYKwgaiPqtmYasLysmDMA_4PL1plDSPbDIMn1PeRIWzy_LAxFPzg4PrgkRXIvco0IUJ6JAYEFqKRvsELwY18pYBgZA_Q1ik5NBmT6ZqPS2jKsy10MUuAindS5o_d-aaj0n44._MabpmfkqBzHLr2kFeUvV9gHns8V6IU7xwL2BcLORWc&dib_tag=se&keywords=kk+kc04+5.8+ghz+600mw+fpv+camera%2Ftransmitter&qid=1796839289&sprefix=%2Caps%2C116&sr=8-1) | 1        | \$27.99     |
| [UHF receiver antenna 400-960 MHz](https://www.amazon.com/Bingfu-Microphone-400MHz-960MHz-Amplifier-Transmitter/dp/B07R4PGZK3/ref=sr_1_1_sspa?crid=UB00C8NI7MIF&dib=eyJ2IjoiMSJ9.mWmflzcqKO5s2lNbGEvfx_dDkeXAjt0-kytso4m0ZEsFQ6XfoD37R6Pup66wDxIGh6DBFq6vvKKHaBOktmziry_4ur3g-gSkj3_zMibnHlqJO5R_tIGtn25Dy868m1BV4AirMgjO-c2MBwjvVc26v6D49ZWGGHtLstfVx4ihy1fIxvXTEAa7s9oh2lJd2dH05ZSXu12kfTCvfThI4hYnmpAQ_-S9uY6p6H2wgKUb0Do.od3t6BaFjFOlt2BEM1ylZS29E5eNcFNhqDfe3TF8LSI&dib_tag=se&keywords=uhf%2Breceiver%2Bantenna%2B400-960%2Bmhz&qid=1796839357&sprefix=%2Caps%2C132&sr=8-1-spons&sp_csd=d2lkZ2V0TmFtZT1zcF9hdGY&th=1) | 1        | \$9.49     |                                                                                                      
| [HiLetgo NRF24L01+PA+LNA transceiver (2pcs)](https://www.amazon.com/HiLetgo%C2%AE-NRF24L01-Wireless-Transceiver-Compatible/dp/B00WG9HO6Q/ref=sr_1_1?crid=1A67LX0IUQP8Q&dib=eyJ2IjoiMSJ9.7M0mTCgqTI8YwyvsFxSUhaN8aj3YgnnTkgndnAPp8SAan-IlhrxClq8vt5D3Xhmz-hndkCXjEMTBLg5rD5GNgjYoNDEKbRbLHNAt7tDCquLWkyPzU8aNhe1BozYJPutQ3pSSjw__24hnflaYR-xkcW7o9uXb7xT9Kov4LW01sZsucgatJ1zyVSFWUHL2E7SQ5BsAs0yGjv-FpRDPPwEjDs989rJrbnzF5Vkk0hpGpqg.x4xZLaSltej1Qh9KPj5hiToW07AwWZTlOo_KIKaQJWk&dib_tag=se&keywords=hiletgo%2Bnrf24l01%2Bpa%2Blna%2Btransceiver%2B(2pcs)&qid=1796839647&sprefix=%2Caps%2C75&sr=8-1&th=1) | 1        | \$8.48    |
| [RadioLink T8S 8-ch transmitter+ R8EF receiver](https://www.amazon.com/Radiolink-Controller-Receiver-Transmitter-Gamepad/dp/B07WR9Y1HG/ref=sr_1_1_sspa?crid=2BUIGO75RTESE&dib=eyJ2IjoiMSJ9.S9d6ONKo9GjCR5NZp-z2u2QPSyLXZqDjdeAldNi9UnpWUmivabOxdNb74cMi7nD2Rc0cWrE2kcbAzs6fLYY48N3MCjnpSoQ5hBbqgLABjV6HgHwu6a8zod830uGSVi4Iq4WVCBqyhMNlDsvKVR5RwpEQrXz8162TpU2heEJyk93qG12tm4mFm7sEkMPErHJT7HJvG9CtivzSULNhOEeTn-ZTtSyofMFd1ELUNpzntJghk4GBT7-NjKuYuMZluLUd1L3aFB5JlRZGeLNrCYkCSzNs3zGvVXVfZLlBi9fzYyM.lQlk7rEATMlBY2wPdzzQEEgNRbukTRaP5yo3T8_aV3A&dib_tag=se&keywords=RadioLink%2BT8S%2B8-ch%2Btransmitter%2B%2BR8EF%2Breceiver&qid=1796839689&sprefix=radiolink%2Bt8s%2B8-ch%2Btransmitter%2B%2Br8ef%2Breceiver%2Caps%2C104&sr=8-1-spons&sp_csd=d2lkZ2V0TmFtZT1zcF9hdGY&th=1) | 1        | \$51.49     |
| [400 mAh 2S 7.4V 30C LiPo battery](https://www.amazon.com/Crazepony-400mAh-Battery-Racing-Quadcopter/dp/B07PF8ZJKX/ref=sr_1_1?crid=MWOJRVW6INKN&dib=eyJ2IjoiMSJ9.jjoEs-Ab2K7Ahy4WaHPkTocCOF31OMFyQt_oCshsdYkYxESGBQeOOM44v00OkQGiysRDgWJHg7Bx3UvQXxtg9zdWXZk-XLZsoEFLjhrfN2ER9LA0WuA7OJuSAEL_E7uKgOMc2-gV77L-czgT5QINZz8zO5zzgdoqy7CWQkgoqg_Ysi5LLCQzwfen_hTt4O_R8BYDEI2Q_1gAKXB3f5hzdLMU7zWdcArIGQRCGoEu-Q9V76pi3CAgQtmeGRsfuGNC8DGgakinSU9s7eQ-I9PjXh4weC7iARyo4OoV0lPs1eU.B-YfFMM-mp4E2SPR8uaqsRW2GBl4eGz9R3wGfsLfB90&dib_tag=se&keywords=400+mAh+2S+7.4V+30C+LiPo+battery&qid=1796839781&sprefix=400mah+2s+7.4v+30c+lipo+battery%2Caps%2C97&sr=8-1) | 2 | \$22.99 |
| [Wifi antenna (2-pack)](https://www.amazon.com/Antenna-Receivers-Wireless-Bluetooth-Signal%EF%BC%8CSlinkdsco/dp/B0F7HGN8SB/ref=sr_1_5?crid=85CBAPBIIY2C&dib=eyJ2IjoiMSJ9.O7tuFcpzT8cy9tzQ_4CRWVlQ2blpxoJ1utex9y9A9M5-9vGmr34Ujw_gYueR13fjKVM9195vPqY5HS2pcut1-vpMq4osmwadp7w10Gf4VtzozKsU1kclkXLKuvgf6TpNi7qxDpsEinFq9uxCHRtcqhpaIlfW8DuepTR4E3a8BdkEVBN7mQsVVmbfRv2YivKn8bDRR139aPFn04XYvwKr6wwXgNos_HsTNah5Tjv8I6U.Gkkp0--KdccZSGVp_UWoo3zrjaO7bgmBDpbZABTG7M0&dib_tag=se&keywords=Wifi%2Bantenna%2B(2-pack)&qid=1796839880&refinements=p_36%3A900-1500&rnid=386442011&sprefix=wifi%2Bantenna%2B2-pack%2B%2Caps%2C186&sr=8-5&th=1) | 1        | \$9.95  |
| [3D Printed Robot Shell]()                                                                                                                                                                                                                                                                                                                                                                                                                                                                | 1        | \$50.00     |
| **Total**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |          | \$196.36 |


The schematic below (from [Cirkit Robot Schematic URL](../Hardware/Robot%20Hardware%20Schematic)) diagrams the architecture of each hardware added onto the robot:powerpoint

![](Images/RobotSchematic<img width="1946" height="1919" alt="robot-hardware-documentation" src="https://github.com/user-attachments/assets/8006e22c-0b52-42f2-81f3-7c73e1972566" />
.png)

The schematic below (from [Cirkit Camera Schematic URL](../Hardware/Camera%20Hardware%20Schematic)) diagrams the architecture of the camera:

<img width="770" height="746" alt="camera-hardware-documentation" src="https://github.com/user-attachments/assets/18c319e6-c608-4ad5-b5b1-9d606431d44f" />



An assembled robot complete with the updated [3D-printed final casing](../Hardware/3D%20Case%20Model/RobotCover_final_v11.stl):

<img width="566" height="319" alt="Screenshot 2026-12-09 at 11 54 03 AM" src="https://github.com/user-attachments/assets/5e2a009a-46cc-4f0f-b180-702e30c9fa68" />
                                                                                                                                                                                                                                                                                                                                                                                             |          | \$50  |

<a href=02-Getting-Started.md>Previous: Getting Started</a>

<a href=04-Software.md>Next: Software</a>
