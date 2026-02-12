package com.loadlink.user.service;

import com.loadlink.user.dto.UserRegistrationRequest;
import com.loadlink.user.model.User;
import com.loadlink.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.time.LocalDateTime;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class UserService {
    
    private final UserRepository userRepository;
    
    @Transactional
    public User register(UserRegistrationRequest request) {
        if (userRepository.existsByPhoneNumber(request.getPhoneNumber())) {
            throw new RuntimeException("Phone number already registered");
        }
        
        User user = new User();
        user.setPhoneNumber(request.getPhoneNumber());
        user.setEmail(request.getEmail());
        user.setFullName(request.getFullName());
        user.setUserType(User.UserType.valueOf(request.getUserType()));
        user.setBvnNumber(request.getBvnNumber());
        user.setDriverLicenseNumber(request.getDriverLicenseNumber());
        user.setVehiclePlateNumber(request.getVehiclePlateNumber());
        
        return userRepository.save(user);
    }
    
    public User getUser(UUID id) {
        return userRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("User not found"));
    }
    
    @Transactional
    public User verifyUser(UUID id) {
        User user = getUser(id);
        user.setVerificationStatus(User.VerificationStatus.VERIFIED);
        user.setUpdatedAt(LocalDateTime.now());
        return userRepository.save(user);
    }
}