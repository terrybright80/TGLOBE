package com.loadlink.user.dto;

import lombok.Data;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

@Data
public class UserRegistrationRequest {
    
    @NotBlank(message = "Phone number is required")
    @Pattern(regexp = "^[0-9]{11}$", message = "Invalid Nigerian phone number")
    private String phoneNumber;
    
    private String email;
    
    @NotBlank(message = "Full name is required")
    private String fullName;
    
    @NotBlank(message = "User type is required")
    private String userType;
    
    private String bvnNumber;
    private String driverLicenseNumber;
    private String vehiclePlateNumber;
}